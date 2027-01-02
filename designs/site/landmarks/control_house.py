"""The control house of a great power station: a half round room on top, where the whole line to the city is drawn on one wall.

  Layer -6  the emergency generator and its fuel, cables | layer 0  lobby, relays, batteries, kitchen, shower
  Layer 6   the control room, half a drum 17 wide, supervisor behind glass on layer 10 | offices and archive in front
  Layer 12  one long room with a window to the south | layers 17, 18  roofs and the mast
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, SIDES, log, slab, stairs
from turbine_kit import BARS, BLUE, DARK, GRATING, GREY, LAGGING, LAMP, PALE, WHITE, Pen, button, chain, lever

d = Design("control_house", "Control house", size=41, world="site")
pen = Pen(d)
face, window, cornice, pipe = pen.face, pen.window, pen.cornice, pen.pipe
STEEL, TILE, TILE_2 = "polished_andesite", "polished_diorite", "smooth_stone"
CX, CZ = 20, 3                                                    # The middle of the half circle
ROOF, CEILING = 20, 18


def flight(x, y, z, facing, rise, width=1, material="polished_andesite"):
    """Like d.flight, and open above below ground too."""
    d.flight(x, y, z, facing, rise, width=width, material=material, under=material)
    dx, dz = SIDES[facing]
    wx, wz = {"north": (1, 0), "east": (0, 1), "south": (-1, 0), "west": (0, -1)}[facing]
    for w in range(width):
        for i in range(rise):
            for up in range(1, 5):
                if y + i + up <= 0:
                    d.set(x + dx * i + wx * w, y + i + up, z + dz * i + wz * w, "air")


def way(x1, y, z1, x2, z2, high=3, lintel=BLUE):
    """A doorway through a wall, with a coloured lintel."""
    d.box(x1, y, z1, x2, y + high - 1, z2, "air")
    if lintel:
        d.box(x1, y + high, z1, x2, y + high, z2, lintel)


def ring(y1, y2, inner, outer, block, cx=CX, cz=CZ, south=True):
    """Every block whose middle lies between these distances from the middle of the drum, on its south side."""
    for x in range(0, 41):
        for z in range(cz if south else 0, 41):
            if inner < math.hypot(x - cx, z - cz) <= outer:
                d.box(x, y1, z, x, y2, z, block)


# ------------------------------------------------------------------------------------------------ Grounds

d.box(0, 0, 0, 40, 0, 40, "grass")
d.box(1, 0, 1, 39, 0, 38, "cobbles")
d.box(17, 0, 0, 23, 0, 40, "paving")
d.box(0, 0, 22, 4, 0, 26, "paving")
d.box(2, 0, 37, 38, 0, 38, "paving")

# ------------------------------------------------------------------------------------------------ The cellar

d.box(4, -7, 4, 36, -1, 35, "foundation")
d.box(5, -6, 5, 35, -6, 34, TILE_2)
# generator hall, fuel, cables, the foot of the stairs
ROOMS = {"generator": (19, 9, 35, 25), "fuel": (5, 15, 17, 25), "cables": (5, 5, 17, 13), "foot": (30, 27, 35, 34)}
for name, (x1, z1, x2, z2) in ROOMS.items():
    d.box(x1 - 1, -5, z1 - 1, x2 + 1, -1, z2 + 1, WHITE)
for name, (x1, z1, x2, z2) in ROOMS.items():
    d.dig(x1, -5, z1, x2, -1, z2)
    d.walls(x1 - 1, -5, z1 - 1, x2 + 1, -5, z2 + 1, lambda x, y, z: GREY)
for name in ROOMS:
    x1, z1, x2, z2 = ROOMS[name]
    d.dig(x1, -5, z1, x2, -5, z2)

# ------------------------------------------------------------------------------------------------ Ground floor: the broad base


def skin(x1, z1, x2, z2, y1, y2, lining=WHITE):
    """An outer wall with a lining one block inside."""
    d.walls(x1 + 1, y1, z1 + 1, x2 - 1, y2, z2 - 1, lining)
    d.walls(x1, y1, z1, x2, y2, z2, "wall")


d.box(3, 0, 3, 37, 0, 36, "foundation")
d.box(5, 0, 5, 35, 0, 34, TILE_2)
skin(3, 3, 37, 36, 1, 6)
d.walls(3, 1, 3, 37, 2, 36, "foundation")
d.box(3, 6, 3, 37, 6, 26, "paving")
d.box(5, 5, 5, 35, 5, 25, WHITE)
d.box(5, 5, 5, 35, 5, 25, "air")
d.box(4, 6, 4, 36, 6, 26, "flat_roof")
d.walls(3, 6, 3, 37, 6, 36, "trim")
d.walls(3, 7, 3, 37, 7, 26, "trim_wall")
# ---- The front block, two storeys across, and the long room on top of it
d.box(4, 1, 26, 36, 5, 26, WHITE)
skin(3, 26, 37, 36, 7, 11)
d.box(5, 6, 27, 35, 6, 34, "floor")
d.box(3, 12, 26, 37, 12, 36, "trim")
d.box(4, 12, 27, 36, 12, 35, "flat_roof")
d.walls(3, 13, 26, 37, 13, 36, "trim_wall")
d.clear(7, 13, 26, 33, 13, 36)
skin(7, 25, 33, 36, 13, 16)
d.box(7, 12, 25, 33, 12, 25, "trim")
d.box(9, 12, 27, 31, 12, 34, "floor")
d.box(7, 17, 25, 33, 17, 36, WHITE)
d.box(7, 18, 25, 33, 18, 36, "flat_roof")
d.walls(7, 17, 25, 33, 18, 36, "trim")
d.walls(7, 19, 25, 33, 19, 36, slab("trim"))

# ------------------------------------------------------------------------------------------------ The drum

ring(6, 6, -1, 16.4, lambda x, y, z: PALE)
ring(6, 6, 16.4, 17.5, "trim")
ring(7, ROOF, 16.3, 17.5, "wall")
ring(7, ROOF - 1, 15.2, 16.3, WHITE)
d.box(3, 1, 2, 37, ROOF, 3, "wall")
d.box(3, 1, 2, 37, 2, 2, "foundation")
ring(CEILING, CEILING, -1, 15.2, WHITE)
ring(CEILING + 1, CEILING + 1, -1, 16.3, "foundation")
ring(ROOF, ROOF, -1, 16.3, "flat_roof")
ring(ROOF, ROOF, 16.3, 18.2, "trim")
ring(ROOF + 1, ROOF + 1, 16.4, 17.6, slab("trim"))
d.box(3, ROOF, 2, 37, ROOF, 3, "trim")
d.box(3, ROOF + 1, 2, 37, ROOF + 1, 2, "trim_wall")
for x in range(3, 38):                                            # Clear the room itself
    for z in range(4, 20):
        if math.hypot(x - CX, z - CZ) <= 15.2:
            d.box(x, 7, z, x, CEILING - 1, z, "air")
# Fins all round, and slits of glass between them
SLITS = []
for k in range(1, 18):
    a = math.pi * k / 18
    if k % 2:
        for r in (18.1,):
            x, z = round(CX + r * math.cos(a)), round(CZ + r * math.sin(a))
            d.box(x, 7, z, x, ROOF, z, "accent")
            d.set(x, 6, z, "trim") if d.get(x, 6, z) is None else None
    else:
        for r in (15.5, 16, 16.5, 17, 17.4):
            x, z = round(CX + r * math.cos(a)), round(CZ + r * math.sin(a))
            SLITS.append((x, z))
for x, z in SLITS:
    r = math.hypot(x - CX, z - CZ)
    if r > 15.2 and z < 18:
        d.box(x, 12, z, x, 16, z, "air" if r > 16.3 else "glass")
        d.set(x, 11, z, "trim") if r > 16.3 else None
# The back is flat: here the sign of the company is as large as a house
north = face("north", 2)
for a in (3, 4, 10, 30, 36, 37):
    for y in range(1, ROOF + 1):
        north(a, y, 1, "foundation" if y < 3 else "trim" if y == ROOF else "accent")
cornice("north", 2, 5, 9, ROOF)
cornice("north", 2, 31, 35, ROOF)
cornice("north", 2, 11, 29, ROOF)
d.box(12, 7, 2, 28, 17, 2, WHITE)
for n, x in enumerate((24, 19, 14)):
    d.box(x - 0, 8, 1, x + 2, 9 + 3 * n, 1, BLUE)

# ---- The link between the drum and the front
d.box(15, 6, 20, 25, 6, 26, "floor")
skin(15, 18, 25, 26, 7, 15)
ring(7, CEILING - 1, -1, 15.2, lambda x, y, z: "air")
ring(16, CEILING - 1, 15.2, 16.3, WHITE)
ring(16, ROOF - 1, 16.3, 17.5, "wall")
d.box(15, 16, 19, 25, 16, 26, "flat_roof")
for x in (15, 25):
    d.box(x, 16, 20, x, 16, 24, "trim")
d.box(17, 7, 19, 23, 15, 25, "air")
d.box(17, 7, 17, 23, 15, 20, "air")
for side, plane in (("west", 15), ("east", 25)):
    window(side, plane, 22, 24, 8, 14, every=4)
ring(7, 15, 15.2, 16.3, lambda x, y, z: WHITE if not 17 <= x <= 23 and z > 15 else None)

# ------------------------------------------------------------------------------------------------ Façades

south, west, east = face("south", 36), face("west", 3), face("east", 37)
FRONT = [3, 9, 15, 24, 30, 36]
for p in FRONT:
    for a in (p, p + 1):
        for y in range(1, 13):
            south(a, y, 1, "foundation" if y < 3 else "trim" if y == 12 else "accent")
for a, b in ((5, 8), (11, 14), (26, 29), (32, 35)):
    cornice("south", 36, a, b, 12)
    window("south", 36, a, b, 2, 4, every=9)
    window("south", 36, a, b, 8, 10, every=9)
    for x in range(a, b + 1):
        south(x, 6, 1, slab("trim"))
window("south", 36, 17, 23, 8, 10, every=9)
# The long window: the widest in the building, and the only one that is never interrupted
for x in range(10, 31):
    for y in (14, 15, 16):
        d.set(x, y, 36, "air")
        d.set(x, y, 35, "glass_pane")
    d.set(x, 13, 37, slab("trim", top=True))
    d.set(x, 13, 36, "trim")
    d.set(x, 18, 37, slab("trim"))
for x in (7, 8, 32, 33):
    d.box(x, 13, 37, x, 18, 37, "accent") if x in (8, 32) else None
for side, plane, put in (("west", 3, west), ("east", 37, east)):
    for a in (3, 4, 10, 11, 17, 18, 25, 26, 35, 36):
        for y in range(1, 13 if a > 24 else 7):
            put(a, y, 1, "foundation" if y < 3 else "trim" if y in (6, 12) else "accent")
    for a, b in ((5, 9), (12, 16)):
        window(side, plane, a + 1, b - 1, 3, 4, every=9)
        cornice(side, plane, a, b, 6)
    cornice(side, plane, 19, 24, 6)
    cornice(side, plane, 27, 34, 12)
    window(side, plane, 28, 33, 8, 10, every=9)
    window(side, plane, 28, 33, 2, 4, every=9)
    window(side, 7 if side == "west" else 33, 29, 32, 14, 15, every=9)

# The porch
d.box(16, 5, 37, 24, 5, 39, "trim")
d.box(16, 6, 37, 24, 6, 39, slab("trim"))
for x in (16, 24):
    d.box(x, 1, 39, x, 4, 39, "accent")
    d.set(x, 1, 39, "foundation")
for x in (18, 22):
    d.set(x, 5, 38, LAMP)
d.box(17, 1, 35, 23, 4, 36, "air")
d.box(17, 1, 35, 23, 4, 35, lambda x, y, z: BARS if x in (18, 22) else "glass_pane")
d.box(19, 1, 35, 21, 3, 35, "air")
d.box(19, 4, 35, 21, 4, 35, "trim")
d.door(19, 1, 35, "north", hinge="left", open=True)
d.door(21, 1, 35, "north", hinge="right", open=True)
for n in range(3):
    d.box(18 + 2 * n, 7, 37, 18 + 2 * n, 7 + n, 37, BLUE)

# ------------------------------------------------------------------------------------------------ Stairs at both ends of the front

for x1, x2 in ((5, 9), (31, 35)):
    d.box(x1, 6, 27, x2, 6, 34, TILE_2)
    for y in (1, 7):
        d.box(10 if x1 == 5 else 30, y, 27, 10 if x1 == 5 else 30, y + 4, 34, WHITE)
d.box(10, 13, 27, 10, 16, 34, WHITE)
d.box(30, 13, 27, 30, 16, 34, WHITE)
flight(5, 1, 33, "north", 6, width=2)
flight(9, 7, 28, "south", 6, width=2)
flight(34, 1, 33, "north", 6, width=2)
flight(32, 7, 28, "south", 6, width=2)
flight(32, -5, 28, "south", 6, width=2)
for a in (7, 33):
    for z in range(28, 34):
        d.set(a, 7, z, BARS)
        if a == 33:
            d.set(a, 1, z, BARS)
d.set(31, 1, 28, BARS)
d.set(32, 1, 28, BARS)
for xs in ((8, 9), (31, 32)):                                     # Nobody walks into the wells from behind
    for x in xs:
        d.set(x, 13, 28, BARS)
for x in (5, 6, 34, 35):
    d.set(x, 7, 33, BARS)
for x in (7, 33):
    for y in (5, 11):
        d.set(x, y, 27, LAMP)
d.set(8, 16, 30, LAMP)
d.set(32, 16, 30, LAMP)
way(10, 1, 33, 10, 34)
way(30, 1, 33, 30, 34)
d.box(5, 7, 27, 35, 10, 27, "air")
way(10, 7, 27, 10, 28)
way(30, 7, 27, 30, 28)
way(10, 13, 34, 10, 34)
way(30, 13, 34, 30, 34)
for y in range(13, 19):                                           # Up to the roof
    d.set(8, y, 34, "ladder[facing=north]")
d.box(9, 12, 27, 9, 12, 27, "floor")
d.box(8, 12, 27, 8, 12, 27, "floor")

# ------------------------------------------------------------------------------------------------ Ground floor rooms


def light(x, y, z):
    d.set(x, y, z, LAMP)


d.box(17, 1, 5, 17, 5, 26, WHITE)                                 # A passage from the front door to the north door
d.box(23, 1, 5, 23, 5, 26, WHITE)
d.box(5, 1, 22, 17, 5, 22, WHITE)                                 # and one from the west
d.box(23, 1, 22, 35, 5, 22, WHITE)
d.box(23, 1, 14, 35, 5, 14, WHITE)
d.box(18, 0, 4, 22, 0, 34, lambda x, y, z: BLUE if x == 20 else TILE)
d.box(4, 0, 23, 17, 0, 25, lambda x, y, z: BLUE if z == 24 else TILE)
d.box(23, 0, 23, 35, 0, 25, lambda x, y, z: BLUE if z == 24 else TILE)
way(18, 1, 26, 22, 26, high=4)
way(17, 1, 23, 17, 25)
way(23, 1, 23, 23, 25)
d.box(19, 1, 2, 21, 3, 4, "air")                                  # North door
d.door(19, 1, 3, "south", hinge="right", open=True)
d.door(21, 1, 3, "south", hinge="left", open=True)
d.box(18, 4, 1, 22, 4, 1, slab("trim", top=True))
light(20, 4, 2)
d.box(3, 1, 23, 4, 3, 25, "air")                                  # West door
d.door(3, 1, 23, "east", hinge="left", open=True)
d.door(3, 1, 25, "east", hinge="right", open=True)
d.box(2, 4, 22, 2, 4, 26, slab("trim", top=True))
light(3, 4, 24)
for z in (8, 14, 20):
    light(20, 5, z)
for x in (8, 13, 27, 32):
    light(x, 5, 24)
# The ceiling, so that lamps hang from something
d.box(5, 5, 5, 35, 5, 25, lambda x, y, z: None if d.get(x, y, z) not in (None, "air") else WHITE)

# ---- Lobby
d.box(15, 1, 27, 15, 5, 34, WHITE)
d.box(25, 1, 27, 25, 5, 34, WHITE)
d.box(16, 0, 27, 24, 0, 34, lambda x, y, z: BLUE if x == 20 or z == 31 else TILE)
d.box(22, 1, 29, 22, 1, 32, "wood_slab[type=top]")                # The porter's desk, and a wall of keys
d.set(22, 1, 29, "wood")
d.set(22, 1, 32, "wood")
d.set(22, 2, 32, button())
d.set(22, 2, 30, "light_blue_carpet")
d.set(22, 2, 29, "flower_pot")
for y in (2, 3):
    for z in range(28, 33):
        d.set(24, y, z, "tripwire_hook[facing=west]" if (y + z) % 3 else None)
for z in (28, 30, 32):                                            # Helmets on a shelf
    d.set(16, 3, z, slab("wood", top=True))
    d.set(16, 4, z, "white_carpet" if z == 30 else "light_blue_carpet")
d.set(16, 1, 34, "potted_bamboo")
d.set(24, 1, 34, "potted_azalea_bush")
for x in (18, 22):
    light(x, 5, 29)
    light(x, 5, 32)
d.box(16, 5, 27, 24, 5, 34, lambda x, y, z: None if d.get(x, y, z) == LAMP else None)

# ---- Showers and lockers, west of the lobby
way(15, 1, 28, 15, 29)
d.box(11, 0, 27, 14, 0, 34, lambda x, y, z: WHITE if (x + z) % 2 else BLUE)
for z in range(27, 31):
    d.box(11, 1, z, 11, 2, z, (BLUE, WHITE)[z % 2])
    d.set(12, 2, z, button("wall", "east"))
d.box(11, 1, 31, 12, 4, 31, WHITE)
d.box(13, 1, 31, 13, 4, 31, "light_blue_stained_glass_pane")
for x in (11, 13):
    d.set(x, 4, 33, chain())
    d.set(x, 5, 33, DARK)
way(10, 1, 33, 10, 34, lintel=None)
d.box(10, 1, 33, 10, 4, 34, WHITE)                                # No way from the stairs into the shower
d.set(14, 1, 34, "cauldron")
d.set(14, 3, 34, "glass_pane[north=true,south=true]")
d.loot(14, 1, 27, "home", "west")
light(13, 5, 29)
way(10, 1, 27, 10, 27, lintel=None)
d.box(10, 1, 27, 10, 4, 27, WHITE)
way(8, 1, 26, 9, 26)                                              # The stairs open onto the passages
way(31, 1, 26, 32, 26)

# ---- Kitchen, east of the lobby. The table is laid, nobody can sit down
way(25, 1, 28, 25, 29)
d.box(26, 0, 27, 29, 0, 34, lambda x, y, z: "white_terracotta" if (x + z) % 2 else PALE)
way(30, 1, 33, 30, 34, lintel=None)
d.box(30, 1, 33, 30, 4, 34, WHITE)
d.box(29, 1, 27, 29, 1, 33, LAGGING)
d.set(29, 1, 29, "smoker[facing=west]")
d.set(29, 1, 31, "cauldron")
d.set(29, 2, 27, "flower_pot")
d.box(29, 3, 27, 29, 3, 33, slab("wood", top=True))
for z in (28, 30, 32):
    d.set(29, 4, z, ["flower_pot", "light_blue_carpet", "white_carpet"][z % 3])
d.loot(29, 1, 33, "kitchen", "west")
d.box(26, 1, 31, 27, 1, 33, "wood_slab[type=top]")
d.set(26, 2, 31, "stone_pressure_plate")
d.set(26, 2, 33, "stone_pressure_plate")
d.set(27, 2, 32, "stone_pressure_plate")
d.set(27, 2, 33, "cake[bites=4]")
light(27, 5, 30)

# ---- The relay room: cabinets in rows, and ways between them just wide enough for one
d.box(5, 0, 5, 16, 0, 21, lambda x, y, z: "black_concrete" if z % 3 == 0 else PALE)
count = 0
for i, z in enumerate((7, 10, 13, 16, 19)):
    for x in range(6, 16):
        if x == (8, 13, 10, 7, 14)[i]:                            # One gap in each row, never in line with the next
            continue
        count += 1
        pen.cabinet(x, 1, z, "north", count)
        pen.cabinet(x, 1, z + 1, "south", count * 2 + 1)
    for x in range(6, 16):
        d.set(x, 4, z, log("polished_basalt", "x"))
    light(6, 5, z + 2)
    light(15, 5, z - 1)
way(17, 1, 8, 17, 9)
way(14, 1, 22, 15, 22)
d.loot(5, 1, 21, "tools", "north")
d.set(16, 1, 5, "barrel[facing=up]")

# ---- Batteries: shelves of glass jars, joined by copper
way(23, 1, 9, 23, 10)
d.box(24, 0, 5, 35, 0, 13, lambda x, y, z: "light_gray_terracotta" if (x + z) % 2 else "gray_terracotta")
for z in (6, 9, 12):
    for x in range(26, 35):
        if x == 30:
            continue
        d.set(x, 1, z, DARK)
        d.set(x, 2, z, "light_blue_stained_glass" if x % 2 else "white_stained_glass")
        d.set(x, 3, z, "waxed_cut_copper_slab[type=bottom]")
d.box(35, 4, 6, 35, 4, 12, "waxed_copper_block")
for z in (6, 9, 12):
    d.set(35, 3, z, "waxed_copper_block")
    d.box(35, 1, z, 35, 2, z, DARK)
for x in (27, 33):
    for z in (7, 11):
        light(x, 5, z)
d.set(24, 1, 5, "cauldron")
d.set(24, 1, 13, "barrel[facing=up]")

# ---- Telephones and instruments, a smaller relay room
way(23, 1, 18, 23, 19)
way(28, 1, 22, 29, 22)
d.box(24, 0, 15, 35, 0, 21, lambda x, y, z: "black_concrete" if z == 18 else PALE)
for x in range(25, 35):
    if x in (28, 29):
        continue
    pen.cabinet(x, 1, 21, "north", x)
    d.set(x, 1, 15, "note_block" if x % 2 else PALE)
    d.set(x, 2, 15, PALE)
    d.set(x, 2, 16, button("wall", "south") if x % 2 else lever("wall", "south"))
    d.set(x, 3, 15, DARK)
d.box(30, 1, 18, 33, 1, 18, "wood_slab[type=top]")
d.set(31, 2, 18, "flower_pot")
d.set(33, 2, 18, "white_carpet")
light(27, 5, 18)
light(32, 5, 18)
d.loot(35, 1, 18, "office", "west")

# ------------------------------------------------------------------------------------------------ The emergency generator and its fuel

d.box(35, -5, 27, 35, -5, 27, "air")
d.box(30, -5, 26, 31, -3, 26, "air")                              # From the foot of the stairs
d.box(18, -5, 20, 18, -3, 21, "air")
d.box(12, -5, 14, 13, -3, 14, "air")
d.box(19, -6, 9, 35, -6, 25, lambda x, y, z: BLUE if z in (12, 20) and 21 <= x <= 33 or x in (21, 33) and 12 <= z <= 20 else "polished_andesite")
# A diesel engine as long as a lorry, with the generator it turns
d.box(23, -5, 15, 31, -5, 17, GREY)
d.box(23, -4, 15, 28, -3, 17, BLUE)
d.box(23, -2, 16, 28, -2, 16, WHITE)
for x in range(23, 29):
    d.set(x, -2, 15, stairs(LAGGING, "south"))
    d.set(x, -2, 17, stairs(LAGGING, "north"))
    if x % 2:
        d.set(x, -3, 15, "blast_furnace[facing=north]")
        d.set(x, -3, 17, "blast_furnace[facing=south]")
d.box(29, -4, 16, 29, -3, 16, DARK)
d.box(30, -4, 15, 32, -2, 17, WHITE)
d.box(31, -4, 15, 31, -2, 17, PALE)
d.box(30, -5, 15, 32, -5, 17, GREY)
d.box(22, -4, 15, 22, -2, 17, BARS)                               # The radiator
d.box(21, -5, 15, 21, -2, 17, DARK)
for x in (24, 27):                                                # Exhaust, to the chimney outside
    d.set(x, -1, 16, DARK)
d.box(24, -1, 10, 24, -1, 16, DARK)
d.box(27, -1, 10, 27, -1, 16, DARK)
d.box(24, -1, 10, 38, -1, 10, DARK)
# Switch number 0
d.box(25, -5, 21, 28, -5, 21, PALE)
d.box(25, -5, 22, 28, -4, 22, PALE)
d.box(25, -3, 22, 28, -3, 22, slab("polished_deepslate"))
d.set(26, -4, 21, "lever[face=floor,facing=north]")
d.set(25, -4, 22, LAMP)
d.set(28, -4, 22, LAMP)
d.set(28, -4, 21, button())
d.set(25, -4, 21, "red_carpet")
d.mark(26, -4, 21, "switch", "north", 0)
for x, z in ((22, 11), (29, 12), (22, 22), (32, 21), (34, 14)):
    light(x, -1, z)
for z in (11, 13, 15):                                            # Starting air bottles along the wall
    d.box(35, -5, z, 35, -3, z, "light_blue_terracotta")
    d.set(35, -2, z, button())
d.loot(19, -5, 24, "tools", "east")
d.set(19, -5, 25, "barrel[facing=up]")
d.set(19, -5, 23, "crafting_table")
d.set(34, -5, 25, "cauldron")
# Fuel: a tank in a basin that would hold all of it
for y in range(-4, 0):
    for z in range(17, 23):
        if math.hypot(y + 2.5, (z - 19.5)) <= 2.4:
            d.box(6, y, z, 14, y, z, "yellow_terracotta")
for x in (6, 10, 14):
    d.box(x, -5, 18, x, -5, 21, GREY)
    for y in range(-4, 0):
        for z in range(17, 23):
            if d.get(x, y, z) == "yellow_terracotta":
                d.set(x, y, z, GREY)
d.walls(5, -5, 16, 15, -5, 24, lambda x, y, z: None)
d.box(15, -5, 15, 15, -5, 25, "polished_deepslate_slab[type=bottom]")
d.box(15, -2, 19, 20, -2, 19, "yellow_terracotta")                # The fuel line
d.box(20, -2, 17, 20, -2, 19, "yellow_terracotta")
d.box(20, -3, 17, 20, -2, 17, "yellow_terracotta")
d.box(20, -4, 17, 20, -3, 17, "yellow_terracotta")
d.box(20, -5, 17, 20, -5, 17, "yellow_terracotta")
light(16, -1, 17)
light(16, -1, 23)
d.set(16, -5, 15, "cauldron")
d.set(17, -5, 15, "barrel[facing=up]")
# Cables on racks, up into the relay room
for z in (6, 9, 12):
    for y, block in ((-4, "orange_terracotta"), (-3, "black_concrete"), (-2, BLUE)):
        d.box(5, y, z, 15, y, z, block if y != -3 else BARS)
    d.box(5, -5, z, 5, -1, z, STEEL)
    d.box(10, -5, z, 10, -1, z, STEEL)
    d.box(15, -5, z, 15, -1, z, STEEL)
light(13, -1, 7)
light(8, -1, 10)
d.set(16, -5, 5, "barrel[facing=up]")
d.loot(17, -5, 5, "warehouse", "south")
# Steps down from the yard in the east
d.box(37, -6, 8, 40, 0, 20, "foundation")
d.dig(38, -5, 12, 39, 0, 18)
d.box(38, -6, 12, 39, -6, 18, TILE_2)
flight(38, -5, 13, "south", 6, width=1)
flight(39, -5, 13, "south", 6, width=1)
d.box(36, -5, 12, 37, -3, 12, "air")
d.box(38, -5, 12, 39, 0, 12, "air")
d.walls(37, 1, 11, 40, 1, 19, lambda x, y, z: BARS if (x == 40 or z == 11) and x > 37 else None)
light(36, -2, 12)
d.box(38, 0, 19, 40, 0, 24, "paving")
# The chimney of the engine
d.box(38, -1, 9, 38, -1, 10, DARK)
d.box(38, 0, 8, 39, 1, 9, "foundation")
d.box(38, 2, 8, 39, 12, 9, lambda x, y, z: "trim" if y in (6, 12) else "accent")
d.set(38, 13, 8, "polished_deepslate_wall")
d.set(39, 13, 9, "polished_deepslate_wall")

# ------------------------------------------------------------------------------------------------ The control room

ring(6, 6, -1, 15.2, lambda x, y, z: BLUE if 9.9 < math.hypot(x - CX, z - 6) <= 10.9 and z > 5 else PALE if (x + z) % 2 else TILE_2)
for x in range(4, 37):                                            # A ceiling of light
    for z in range(4, 19):
        if math.hypot(x - CX, z - CZ) <= 15.2:
            d.set(x, CEILING, z, LAMP if x % 3 != 2 and z % 3 != 0 else WHITE)

# ---- The wall where the whole line is drawn
P = 3
d.box(4, 7, P, 36, CEILING - 1, P, WHITE)
d.box(4, 7, P, 36, 16, P, GREY)
d.box(4, 7, P, 36, 7, P, DARK)
d.box(4, 16, P, 36, 16, P, DARK)


def draw(rows, x0, top, colours):
    for i, row in enumerate(rows):
        for j, key in enumerate(row):
            if key != ".":
                d.set(x0 + j, top - i, P, colours[key])


KEY = {"W": WHITE, "B": BLUE, "O": "orange_concrete", "L": LAMP, "R": "red_concrete", "Y": "yellow_concrete", "G": "green_terracotta", "C": "blue_concrete",
       "K": "black_concrete", "P": PALE, "T": "light_blue_terracotta", "S": "white_terracotta", "D": "cyan_terracotta"}
d.box(4, 8, P, 36, 15, P, "cyan_terracotta")
#     reactor  steam turbine generator breaker  pylons  the city
draw(["..WWW..........................K.",
      ".W...W.......BB..............K.K.",
      "W..O..W.....BBB.BBB.Y..BBBBB.KKL.",
      "W.OLO.WWWWWBBBBPBLBBLBBWWLWW.LKKK",
      "W..O..W.....BBB.BBB.Y..W..W..KLKL",
      ".W...W.......BB........W..W.KKKKK",
      "..WWW........C........WWWWWWLKKLK",
      "CCCCCCCCCCCCCCCCCCCGGGGGGGGGGGGGG"], 4, 15, KEY)
# A rail before it, and a shelf of chart recorders below
for x in range(6, 35):
    if x % 7 != 6:
        d.set(x, 7, 4, slab("polished_deepslate"))

# ---- Two half circles of desks
HEART = (20, 6)
for x in range(4, 37):
    for z in range(6, 16):
        r, a = math.hypot(x - HEART[0], z - HEART[1]), math.degrees(math.atan2(z - HEART[1], x - HEART[0]))
        if math.hypot(x - CX, z - CZ) > 14:
            continue
        gap = abs(a - 90) < (13 if r < 7 else 8) or r > 7 and min(abs(a - 45), abs(a - 135)) < 5
        if gap or a < 8 or a > 172:
            continue
        for inner in (4.4, 8.2):
            if inner < r <= inner + 1:                            # The upright part, with its lamps and dials
                d.set(x, 7, z, PALE)
                n = x * 3 + z * 5
                d.set(x, 8, z, LAMP if n % 7 == 0 else slab("polished_deepslate"))
            elif inner + 1 < r <= inner + 2:                      # The desk, on the side where people sat
                d.set(x, 7, z, "smooth_quartz_slab[type=top]")
                n = (x * 7 + z * 3) % 11
                d.set(x, 8, z, {0: button(), 2: lever(), 3: button(), 5: "light_blue_carpet", 6: "flower_pot", 8: "stone_pressure_plate", 9: lever("floor", "east")}.get(n))

# ---- Switch number 3: the main breaker, in the heart of the desks
for x in range(18, 23):
    for z in range(6, 11):
        r = math.hypot(x - 20, z - 8)
        if r <= 2.3:
            d.set(x, 7, z, "smooth_stone_slab[type=bottom]" if r > 1.1 else BLUE)
d.set(20, 8, 8, DARK)
for x in (19, 21):
    d.set(x, 8, 8, "red_concrete")
    d.set(x, 9, 8, LAMP)
d.set(20, 9, 8, "lever[face=floor,facing=north]")
d.mark(20, 9, 8, "switch", "north", 3)

# ---- The supervisor, behind glass
for x in range(5, 36):
    for z in range(16, 20):
        if math.hypot(x - CX, z - CZ) <= 15.2:
            d.set(x, 10, z, "floor" if z > 16 else WHITE)
            if z == 16:
                for y in (11, 12, 13, 14):
                    d.set(x, y, z, PALE if abs(x - 20) in (3, 8) else "glass")
                d.box(x, 15, z, x, CEILING - 1, z, WHITE)
for x in (11, 15, 25, 29):
    d.box(x, 7, 16, x, 9, 16, WHITE)
for x in (13, 20, 27):
    d.set(x, 10, 16, LAMP)
d.box(16, 10, 19, 24, 10, 21, "floor")
d.box(17, 11, 18, 23, 15, 21, "air")
d.box(16, 11, 17, 24, 11, 17, "wood_slab[type=top]")              # One long desk
d.box(18, 12, 17, 18, 12, 17, button())
d.set(17, 12, 17, "light_blue_carpet")
d.set(22, 12, 17, "flower_pot")
d.set(23, 12, 17, lever())
d.set(13, 11, 17, "bookshelf")
d.set(27, 11, 17, "barrel[facing=up]")
d.loot(28, 11, 17, "office", "west")
d.set(12, 11, 17, "potted_fern")
d.box(17, 11, 21, 23, 11, 21, BARS)
flight(17, 7, 25, "north", 4, width=2, material="wood")
d.clear(17, 11, 21, 18, 11, 21)
for i, z in enumerate((25, 24, 23, 22)):
    d.set(19, 7 + i, z, BARS)
    d.box(19, 7, z, 19, 6 + i, z, WHITE) if i else None
light(21, 15, 22)
d.box(17, 15, 19, 23, 15, 25, lambda x, y, z: LAMP if (x, z) in ((20, 20), (20, 23)) else WHITE)
way(20, 7, 26, 22, 26)
light(21, 10, 19)

# ------------------------------------------------------------------------------------------------ Offices and the archive, desks only

d.box(10, 7, 29, 30, 10, 29, WHITE)
d.box(10, 11, 27, 30, 11, 34, WHITE)
d.box(16, 7, 29, 16, 10, 34, WHITE)
d.box(24, 7, 29, 24, 10, 34, WHITE)
d.box(11, 7, 26, 19, 10, 26, WHITE)
way(13, 7, 29, 14, 29)
way(19, 7, 29, 21, 29)
way(27, 7, 29, 27, 29)
for x in (13, 20, 27):
    light(x, 11, 28)
    light(x, 11, 32)
d.box(12, 7, 33, 14, 7, 33, "wood_slab[type=top]")
d.set(12, 8, 33, "flower_pot")
d.set(13, 8, 33, "white_carpet")
d.box(11, 7, 30, 11, 9, 31, "bookshelf")
d.set(15, 7, 34, "potted_fern")
d.loot(11, 7, 34, "office", "north")
for x in (18, 21):                                                # Four desks that face each other
    d.box(x, 7, 32, x + 1, 7, 33, "wood_slab[type=top]")
    d.set(x, 8, 32, "white_carpet")
    d.set(x + 1, 8, 33, button())
d.set(18, 8, 33, "flower_pot")
d.set(22, 8, 32, "flower_pot")
d.set(17, 7, 30, "barrel[facing=up]")
d.set(23, 7, 30, "cauldron")
for x in (25, 29):                                                # Archive
    for z in range(30, 35):
        d.box(x, 7, z, x, 9, z, "bookshelf" if z % 2 else "barrel[facing=" + ("east" if x == 25 else "west") + "]")
d.box(27, 7, 31, 27, 9, 33, "bookshelf")
d.loot(27, 7, 34, "books", "north")
# Onto the roof of the base, left and right of the drum
way(11, 7, 26, 12, 26)
way(27, 7, 26, 28, 26)
for x in (11, 12, 27, 28):
    d.box(x, 7, 26, x, 9, 26, "air")

# ------------------------------------------------------------------------------------------------ The long room

d.box(11, 12, 27, 29, 12, 34, "floor")
d.box(8, 13, 26, 32, 16, 26, WHITE)
d.box(11, 13, 26, 29, 13, 26, BLUE)
d.box(11, 13, 34, 29, 13, 34, slab("wood", top=True))             # The sill, and the cups that were left on it
for x in (12, 13, 15, 16, 18, 19, 21, 24, 25, 27, 28):
    d.set(x, 14, 34, "flower_pot")
d.set(22, 14, 34, "white_candle[candles=2,lit=false]")
# Every chair of the building, whatever room it came from
CHAIRS = (["polished_deepslate"] * 5 + ["wood"] * 4 + ["smooth_quartz"] * 2)
n = 0
for z in (28, 30, 32):
    for x in range(12, 29):
        if x == 20 and z != 32 or (x, z) in ((12, 28), (28, 28), (27, 28)):
            continue
        n += 1
        d.set(x, 13, z, stairs(CHAIRS[(n * 5 + z) % len(CHAIRS)], "north"))
for x in (15, 20, 25):
    light(x, 16, 31)
    light(x, 16, 28)
d.box(11, 16, 27, 29, 16, 34, lambda x, y, z: None)
way(10, 13, 34, 10, 34, lintel=None)
# The doors stand where the rows leave room
d.box(10, 13, 33, 10, 15, 34, "air")
d.box(30, 13, 33, 30, 15, 34, "air")
d.clear(11, 13, 34, 11, 13, 34)
d.clear(29, 13, 34, 29, 13, 34)

# ------------------------------------------------------------------------------------------------ Roofs and the mast

MX, MZ = 20, 9
for x in (MX - 1, MX + 1):
    for z in (MZ - 1, MZ + 1):
        d.box(x, ROOF + 1, z, x, ROOF + 4, z, BARS)
d.box(MX - 1, ROOF + 5, MZ - 1, MX + 1, ROOF + 5, MZ + 1, GRATING)
d.box(MX - 1, ROOF + 2, MZ, MX + 1, ROOF + 2, MZ, BARS)
d.box(MX, ROOF + 1, MZ, MX, ROOF + 5, MZ, PALE)
d.box(MX, ROOF + 6, MZ, MX, ROOF + 7, MZ, BARS)
d.set(MX, ROOF + 8, MZ, LAMP)
for dx, dz, side in ((-2, 0, "east"), (2, 0, "west")):            # Two dishes that look east and west
    d.box(MX + dx, ROOF + 3, MZ - 1, MX + dx, ROOF + 4, MZ + 1, WHITE)
    d.set(MX + dx, ROOF + 4, MZ, BLUE)
for x in (10, 28):                                                # Ventilation
    d.box(x, ROOF + 1, 6, x + 2, ROOF + 2, 8, PALE)
    d.box(x, ROOF + 3, 6, x + 2, ROOF + 3, 8, slab("trim"))
# From the front roof over the link to the drum
d.box(15, 17, 19, 25, 18, 24, lambda x, y, z: "trim" if d.get(x, y, z) is None else None)
d.box(17, 17, 21, 23, 18, 24, "trim")
d.box(18, 18, 21, 22, 18, 24, "flat_roof")
d.clear(18, 19, 21, 22, 22, 25)
for i, z in enumerate((22, 21)):
    d.box(18, 19, z, 22, 19 + i, z, "trim")
    d.box(18, 19 + i, z, 22, 19 + i, z, stairs("trim", "north"))
d.clear(18, ROOF + 1, 19, 22, ROOF + 1, 20)
d.box(7, 19, 33, 8, 19, 33, BARS)
d.box(7, 19, 34, 7, 19, 35, BARS)
for x in (15, 25):
    for z in range(20, 25):
        if d.get(x, 19, z) is None:
            d.set(x, 19, z, "trim_wall")
d.clear(17, 20, 21, 17, 20, 21)

# ------------------------------------------------------------------------------------------------ Yard

for x in (4, 36):
    d.box(x, 1, 39, x, 4, 39, "trim_wall")
    d.set(x, 5, 39, LAMP)
d.box(6, 1, 38, 14, 1, 38, "wood_leaves[persistent=true]")
d.box(26, 1, 38, 34, 1, 38, "wood_leaves[persistent=true]")
d.box(1, 1, 29, 1, 1, 34, BARS)                                   # Bicycles were kept here
d.box(1, 3, 29, 2, 3, 34, slab("roof"))
for z in (29, 34):
    d.box(1, 1, z, 1, 2, z, "trim_wall")
d.box(1, 1, 8, 1, 2, 9, PALE)
for z in (15, 19):
    d.set(4, 7, z, "trim_wall")
    d.set(4, 8, z, LAMP)
    d.set(36, 7, z, "trim_wall")
    d.set(36, 8, z, LAMP)

d.mark(20, 1, 0, "path", "north")
d.mark(0, 1, 24, "path", "west")
if __name__ == "__main__":
    d.save()
