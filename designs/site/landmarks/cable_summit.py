"""The station at the top: one huge roof that rises towards the edge, and a boarding hall that sticks out over the drop.

  North    boarding hall on struts, two open docks with nothing below | control room over the docks, looking down the ropes
  Middle   engine hall: the rope wheel on layer 10, the drive wheel, 11 across, on layer 4, motors, a corridor with windows for the public
  South    lobby with the souvenir counter, staff rooms with bunks above it
  West     a tower to look from, and the stairs down to the ledge below the hall
  East     terrace over the edge, with coin telescopes and a ladder from the ledge
  Below    a catwalk on the struts, and a store cut into the cliff where somebody kept the best view for himself
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_kit import *
from kit import Design, log

d = Design("cable_summit", "Summit station", size=41, world="site", cliff=(16, 12))
M, ROPES, ROPE, WEST, EAST = 20, (17, 23), 10, 9, 31
LEDGE = -6


def crest(z):
    return 26 - 0.33 * z


def roof(x, z):
    return crest(z) - 0.4 * abs(x - M)


def raise_wall(x, y, z, block):
    for up in range(y, under(roof, x, z) + 1):
        d.set(x, up, z, block)


def skin(x, y, z):
    return "foundation" if y <= 1 else "wall" if y <= 5 else "trim" if y == 6 else "wood"


def below(put, plane):
    return lambda a, y, out, block: put(a, y, out, block) if y <= under(roof, a, plane) else None


def rock(x, y, z):
    """The cliff under the station, with ribs of masonry where it has to carry something."""
    if 8 <= x <= 32 and (x - 8) % 6 == 0 or y == -1:
        return "foundation"
    n = (x * 7 + y * 13 + z * 5 + (x * y) % 11) % 10
    return "stone" if n < 6 else "andesite" if n < 8 else "cobblestone"


# ------------------------------------------------------------------------------------------------ Ground and cliff

d.box(0, -12, 16, 40, -1, 16, rock)
d.box(4, 0, 16, 40, 0, 40, "cobbles")
d.box(0, 0, 16, 40, 0, 16, "foundation")
d.box(12, 0, 38, 28, 0, 40, "paving")
d.box(WEST, 0, 16, EAST, 0, 38, "smooth_stone")
for x in (8, 14, 20, 26, 32):                                       # Buttresses
    for y in range(-12, -2):
        for z in range(16 - (-y - 2) // 4, 16):
            d.set(x, y, z, "foundation")

# ------------------------------------------------------------------------------------------------ What holds the hall

STRUTS = (6, 10, 14, 20, 26, 30, 39)
for x in STRUTS:
    for xx in {10: (10, 11), 30: (29, 30)}.get(x, (x,)):
        for i in range(0, 24):                                      # From the foot of the cliff up to the edge of the floor
            t = i / 23
            z, y = 14 - 11 * t if x < 32 else 14 - 7 * t, -12 + 10 * t
            if x == 6:
                z = 14 - 5 * t
                y = -12 + 5 * t
            d.set(xx, round(y), round(z), RED)
            d.set(xx, round(y) - 1 if round(y) > -12 else -12, round(z), RED)
        d.box(xx, -12, 13, xx, -11, 15, "foundation")
for x in (10, 11, 14, 20, 26, 29, 30):                              # Girders under the floor, and ties back to the rock
    d.box(x, -1, 2, x, -1, 15, STEEL)
    for z in range(10, 16):
        d.set(x, -6, z, STEEL if x in (14, 20, 26) else None)
for z in (2, 7, 13):
    d.box(WEST, -1, z, EAST, -1, z, STEEL)
for x in ROPES:                                                     # Nothing below the docks
    d.clear(x - 2, -2, 3, x + 2, -1, 12)
    d.clear(x - 2, -1, 2, x + 2, -1, 2)

# ------------------------------------------------------------------------------------------------ Shell

d.box(WEST, 0, 2, EAST, 0, 15, lambda x, y, z: RED if x in (14, 26) and z < 13 or z == 13 and 14 <= x <= 26 and x != M else "smooth_stone" if (x + z) % 2 else PALE)
for x in ROPES:
    d.clear(x - 2, 0, 2, x + 2, 0, 12)
d.box(M, 0, 2, M, 0, 12, STEEL)
d.box(WEST, 0, 2, WEST, 0, 15, "trim")
d.box(EAST, 0, 2, EAST, 0, 15, "trim")
for z in range(2, 39):
    for x in (WEST, EAST):
        raise_wall(x, 1, z, skin)
for x in range(WEST, EAST + 1):
    raise_wall(x, 1, 38, skin)
    raise_wall(x, 1, 31, lambda x, y, z: "wall" if y < 6 else "trim" if y == 6 else "wood")
    raise_wall(x, 1, 18, lambda x, y, z: "wall" if y < 6 else "trim" if y == 6 else "wood")
for z in (2, 6, 10, 14, 18, 22, 26, 30, 34, 38):                    # Posts along both sides
    for x, way in ((WEST - 1, "east"), (EAST + 1, "west")):
        if x < M and z in (22, 26):                                 # The tower stands there
            continue
        top = under(roof, x, z)
        for y in range(0 if z < 16 else 1, top + 1):
            d.set(x, y, z, "foundation" if y < 2 else "trim" if y in (2, 6) else "accent" if y < 6 else log("wood_beam"))
        if z < 16:
            d.set(x, -1, z, stairs("trim", way, top=True))
        out = x - 1 if x < M else x + 1
        d.set(out, under(roof, out, z), z, stairs("wood", way, top=True))

# The mouth
for x in range(WEST, EAST + 1):
    for y in range(19, under(roof, x, 2) + 1):
        d.set(x, y, 2, RED)
for x in (8, 9, 10, 30, 31, 32):
    for y in range(0, under(roof, x, 2) + 1):
        d.set(x, y, 2, CREAM if (y // 3) % 2 else RED)
d.box(11, 18, 2, 29, 18, 2, CREAM)
for i, x in enumerate((11, 12)):
    d.set(x, 17, 2, CREAM if i == 0 else stairs("smooth_sandstone", "west", top=True))
    d.set(40 - x, 17, 2, CREAM if i == 0 else stairs("smooth_sandstone", "east", top=True))
d.set(11, 16, 2, stairs("smooth_sandstone", "west", top=True))
d.set(29, 16, 2, stairs("smooth_sandstone", "east", top=True))
peaks(below(pen(d, "north", 2), 2), 15, 19, flip=True)
for x in (14, 20, 26):
    d.set(x, 17, 2, LAMP)
for x in (9, 31):
    d.set(x, 9, 1, LAMP)

# Roof
sheet(d, 6, 34, 0, 40, roof)
sheet(d, 6, 34, 0, 0, roof, "mangrove", 4, "mangrove_planks")
sheet(d, 6, 34, 40, 40, roof, "wood", 3)
for z in (5, 9, 13, 21, 25, 29):                                    # Trusses
    for x in range(10, 31):
        d.set(x, under(roof, x, z), z, "wood")
    y = under(roof, 10, z) - 1
    d.box(10, y, z, 30, y, z, log("wood_beam", "x"))
    for x in (15, 20, 25):
        d.box(x, y + 1, z, x, under(roof, x, z), z, log("wood_beam"))
    for x in (13, 27):
        d.set(x, y - 1, z, LAMP)
for x1, x2, z1, z2 in ((23, 27, 21, 24), (23, 27, 26, 29), (13, 17, 21, 24), (13, 17, 26, 29)):   # Skylights over the wheels
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if z not in (21, 25, 29):
                for y in range(under(roof, x, z) + 1, math.ceil(roof(x, z)) + 1):
                    if d.get(x, y, z) is not None:
                        d.set(x, y, z, "glass")
for z in (8, 34):                                                   # Vents
    top = math.ceil(crest(z))
    d.box(M - 1, top - 1, z - 1, M + 1, top + 1, z + 1, lambda x, y, z: "wood" if y <= top else slab("roof"))

# Side windows
for z in (3, 7, 11, 15, 19, 23, 27, 31, 35):
    for side, plane in (("west", WEST), ("east", EAST)):
        if side == "west" and z in (19, 23, 27):
            continue
        top = under(roof, plane, z + 2)
        window(d, side, plane, z, z + 2, 8, min(13, top - 1))
        if z < 14:
            window(d, side, plane, z, z + 2, 2, 4)
        elif z > 30 or side == "east" and z > 22:
            window(d, side, plane, z, z + 2, 2, 4)

# ------------------------------------------------------------------------------------------------ Boarding hall

for x in (*range(10, 15), M, *range(26, 31)):
    d.set(x, 1, 2, BARS if x != M else LAMP)
for z in range(3, 14):                                              # Rails at the docks, with a gate for each
    for x in (14, 26):
        d.set(x, 1, z, BARS if z not in (6, 7, 13) else None)
for x in (*range(15, 20), *range(21, 26)):
    d.set(x, 1, 13, BARS)
for x in ROPES:
    for dx in (-2, 2):
        d.set(x + dx, 0, 12, "hay_block[axis=z]")
        d.set(x + dx, -1, 12, stairs("polished_deepslate", "south", top=True))
for z in (4, 5, 9, 10):
    d.set(10, 1, z, stairs("wood", "west"))
    d.set(30, 1, z, flap("cherry" if z % 2 else "warped", "west"))
    d.set(30, 2, z, flap("cherry" if z % 2 else "warped", "west"))
d.set(10, 1, 7, "barrel[facing=up]")
d.set(10, 2, 7, "potted_spruce_sapling")
bin(d, 30, 1, 12)
d.box(12, 1, 18, 13, 3, 18, "air")                                  # To the engines, and to the corridor
d.door(12, 1, 18, "south", hinge="right", open=True)
d.set(13, 1, 18, "wall")
d.set(13, 2, 18, "wall")
d.box(12, 3, 18, 13, 3, 18, "trim")
d.clear(28, 1, 18, 29, 3, 18)
d.box(27, 4, 18, 30, 4, 18, "trim")

# ------------------------------------------------------------------------------------------------ Engine hall

d.box(10, 0, 19, 25, 0, 30, lambda x, y, z: RED if math.hypot(x - M, z - 25) > 5.6 and math.hypot(x - M, z - 25) <= 6.6 else "polished_andesite" if (x // 2 + z // 2) % 2 else "smooth_stone")
bullwheel(d, M, 4, 25, 5.4, spokes=6)
bullwheel(d, M, ROPE, 25, 3.3, spokes=6)
d.box(M, 1, 25, M, 13, 25, rod("y"))
d.box(M - 1, 0, 24, M + 1, 0, 26, STEEL)
for dx, dz, way in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
    for y in (1, 5):
        d.set(M + dx, y, 25 + dz, stairs("polished_deepslate", way))
    for y in (3, 9):
        d.set(M + dx, y, 25 + dz, stairs("polished_deepslate", way, top=True))
d.box(13, 13, 25, 27, 13, 25, RED)                  # The beam that holds the shaft's upper end
d.box(M - 1, 12, 25, M + 1, 12, 25, STEEL)
for n, x in enumerate(ROPES):
    d.clear(x, ROPE, 18, x, ROPE, 18)
    d.box(x, ROPE, 0, x, ROPE, 24, chain("z"))
    d.mark(x, ROPE, 0, "cable", "north", n)
    for z in (20,):                                                 # Guide rollers, on hangers
        d.set(x, ROPE - 1, z, "grindstone[face=floor,facing=east]")
        d.set(x, ROPE - 2, z, STEEL)
d.box(ROPES[0], ROPE - 2, 20, ROPES[1], ROPE - 2, 20, RED)

for x1, x2, gear in ((10, 12, 13), ):                               # Motor and gearbox, west; the one in the east is the spare
    for z in (23, 27):
        d.box(x1, 1, z - 1, x2, 1, z + 1, STEEL)
        d.box(x1, 2, z - 1, x2, 3, z, lambda x, y, zz: rod("x") if zz == z - 1 else RED)
        d.set(x2, 2, z, BRASS)
        d.box(x1, 2, z + 1, x2, 2, z + 1, "grindstone[face=floor,facing=east]")
    d.box(13, 1, 24, 14, 3, 26, lambda x, y, z: BRASS if y == 2 else STEEL)
    d.box(13, 4, 24, 14, 4, 26, STEEL)
    d.box(10, 2, 25, 12, 2, 25, rod("x"))
d.set(14, 3, 25, LAMP)
# Switchgear on the north wall
d.box(15, 1, 19, 20, 3, 19, lambda x, y, z: "smooth_stone" if y == 1 else LAMP if y == 3 and x % 2 else PALE)
for x in range(15, 21):
    d.set(x, 2, 20, button("south"))
d.set(22, 1, 19, "barrel[facing=up]")
d.set(23, 1, 19, "barrel[facing=up]")
d.set(22, 2, 19, "barrel[facing=south]")
d.set(24, 1, 19, "cauldron")
d.set(15, 1, 30, "smithing_table")
d.set(16, 1, 30, "crafting_table")
d.set(17, 1, 30, "anvil[facing=east]")
d.loot(24, 1, 30, "tools", "north")
for x in (22, 23):
    d.set(x, 1, 30, rod("x"))
d.set(25, 1, 30, "blast_furnace[facing=north]")
d.door(13, 1, 31, "north", open=True)

# The public goes past behind glass
d.box(26, 1, 19, 26, 4, 30, lambda x, y, z: RED if y == 1 else "trim" if y == 4 or z in (19, 22, 27, 30) else "glass")
d.door(26, 1, 29, "west", open=True)
d.box(27, 0, 19, 30, 0, 30, lambda x, y, z: RED if x in (27, 30) else CREAM if (x + z) % 2 else "polished_granite")
d.clear(28, 1, 31, 29, 3, 31)
d.box(27, 4, 31, 30, 4, 31, "trim")
d.box(26, 5, 19, 30, 5, 30, "floor")
for z in (21, 25, 29):
    d.set(28, 5, z, LAMP)
d.door(EAST, 1, 20, "east", open=True)
d.door(EAST, 1, 21, "east", hinge="right", open=True)
for z in (24, 25, 26):
    d.set(30, 1, z, stairs("wood", "east"))
planter(d, 30, 1, 29)

# Galleries on layer 5, from the staff rooms round to the controls
d.box(10, 5, 16, 12, 5, 30, "floor")
d.box(26, 5, 16, 30, 5, 18, "floor")
for z in range(19, 31):
    if z not in (24, 25, 26):
        d.set(12, 6, z, BARS)
    d.set(26, 6, z, BARS)
d.box(12, 6, 24, 12, 6, 26, BARS)
for x in (11, 29):
    for z in (18, 31):
        d.box(x, 6, z, x, 7, z, "air")
        d.clear(x, 6, z, x, 7, z)
        d.door(x, 6, z, "north", open=True)
for x in (10, 11, 12, 28, 29, 30):
    d.set(x, 6, 16, BARS)

# ------------------------------------------------------------------------------------------------ Control room, hung over the docks

d.box(13, 5, 14, 27, 5, 19, "floor")
d.box(13, 9, 14, 27, 9, 19, "wood")
d.walls(13, 6, 14, 27, 8, 19, lambda x, y, z: "wood" if y == 6 and z != 14 else CREAM)
d.box(14, 6, 14, 26, 6, 14, RED)
d.box(14, 7, 14, 26, 8, 14, lambda x, y, z: STEEL if x in (17, 23) else "glass")
d.box(14, 7, 19, 26, 8, 19, lambda x, y, z: CREAM if x in (17, 20, 23) else "glass")
d.box(13, 5, 14, 27, 5, 14, "trim")
for x in (13, 27):
    d.box(x, 1, 14, x, 4, 14, log("wood_beam"))
    d.set(x, 7, 15, "glass")
    d.door(x, 6, 17, "east" if x == 13 else "west", "mangrove", open=True)
    d.box(x, 6, 18, x, 8, 18, "wood")
d.box(14, 6, 15, 26, 8, 18, "air")
for x in range(13, 28):
    d.set(x, 5, 13, slab("trim", top=True))
d.box(17, 6, 15, 23, 6, 15, lambda x, y, z: DARK)
for x in (18, 19, 21, 22):
    d.set(x, 7, 15, "repeater[facing=south,delay=2]" if x in (18, 22) else "comparator[facing=south]")
d.set(17, 7, 15, "note_block")
d.set(23, 7, 15, "flower_pot")
d.set(20, 7, 15, "lever[face=floor,facing=north]")
d.mark(20, 7, 15, "switch", "south", 0)
seat(d, 20, 6, 17, "south", "mangrove")
d.box(14, 6, 15, 15, 6, 15, "bookshelf")
d.set(14, 7, 15, "potted_red_tulip")
d.box(24, 6, 18, 26, 6, 18, "red_wool")                             # A sofa for the nights when somebody had to stay
d.set(26, 6, 15, "furnace[facing=south]")
d.set(25, 6, 15, "barrel[facing=up]")
d.set(25, 7, 15, "cake[bites=3]")
d.loot(14, 6, 18, "office", "north")
d.set(16, 6, 18, "bell[attachment=floor,facing=north]")
for x in (16, 20, 24):
    d.set(x, 9, 16, LAMP)
d.box(19, 6, 16, 21, 6, 16, "red_carpet")

# ------------------------------------------------------------------------------------------------ Lobby and souvenirs

d.box(10, 0, 32, 30, 0, 37, lambda x, y, z: RED if z in (32, 37) or x in (10, 30) else CREAM if (x + z) % 2 else "polished_granite")
d.box(10, 5, 31, 30, 5, 37, "floor")
d.box(17, 1, 38, 23, 5, 39, "trim")
d.box(18, 1, 38, 22, 4, 39, "air")
d.clear(18, 1, 38, 22, 4, 39)
for x, way in ((18, "west"), (22, "east")):
    d.set(x, 4, 39, stairs("trim", way, top=True))
    d.door(x, 1, 38, "north", hinge="left" if x == 18 else "right", open=True)
for x in (19, 20, 21):
    d.set(x, 4, 38, GLASS)
for x in (17, 20, 23):
    d.set(x, 6, 39, LAMP)
for x1, x2 in ((11, 15), (25, 29)):
    window(d, "south", 38, x1, x2, 2, 4, head="trim")
    window(d, "south", 38, x1, x2, 7, 8 if x1 == 11 else 8)
window(d, "south", 38, 18, 22, 8, 10)
for x in (9, 16, 24, 31):
    for y in range(1, min(9, under(roof, x, 39)) + 1):
        d.set(x, y, 39, "foundation" if y < 2 else "trim" if y == 6 else "accent")
d.flight(17, 1, 33, "west", 5, width=2, material="wood", under="wood")
for x in range(14, 18):
    d.set(x, 6, 34, "wood_fence")
d.set(18, 6, 33, "wood_fence")
d.set(18, 6, 32, "wood_fence")
# The counter: snow globes, plush goats, small cable cars
d.box(11, 1, 35, 15, 1, 35, "mangrove_planks")
d.set(15, 1, 36, "mangrove_planks")
d.set(15, 1, 37, "mangrove_fence_gate[facing=east,open=true]")
for x in range(11, 15):
    d.set(x, 2, 35, ("white_stained_glass", None, "red_candle[lit=false]", "decorated_pot")[x - 11])
d.box(10, 1, 36, 10, 2, 37, "chiseled_bookshelf[facing=east]")
d.loot(12, 1, 37, "shop", "north")
for x, y, colour in ((26, 1, "white"), (26, 2, "red"), (30, 1, "white"), (30, 2, "brown")):
    d.set(x, y, 34 if x == 30 else 35, colour + "_wool")
d.box(25, 1, 34, 27, 1, 35, slab("wood", top=True))
d.set(25, 2, 34, "potted_poppy")
d.set(26, 2, 35, "mangrove_button[face=floor,facing=north]")
d.set(27, 2, 34, "white_wool")
d.set(27, 3, 34, "stone_button[face=floor,facing=north]")
bin(d, 24, 1, 37)
for x in (13, 20, 27):
    d.set(x, 5, 35, LAMP)
d.set(20, 1, 32, "bell[attachment=floor,facing=north]")

# ------------------------------------------------------------------------------------------------ Staff rooms

d.box(18, 6, 34, 30, 9, 34, lambda x, y, z: "wood" if y <= under(roof, x, z) else None)
for x in (18, 25):
    for z in range(34, 38):
        for y in range(6, under(roof, x, z) + 1):
            d.set(x, y, z, "wood")
d.door(20, 6, 34, "south", open=True)
d.door(26, 6, 34, "south", open=True)
for x, colour in ((21, "red"), (23, "white")):                      # Bunks
    d.bed(x, 6, 36, "south", colour)
    d.box(x, 7, 36, x, 7, 37, slab("wood", top=True))
    d.bed(x, 8, 36, "south", "red" if colour == "white" else "white")
    d.set(x + 1, 6, 37, "barrel[facing=up]")
for y in (6, 7, 8):
    d.set(24, y, 35, ladder("west"))
d.bed(19, 6, 36, "south", "red")
d.set(24, 7, 37, "flower_pot")
d.box(20, 6, 35, 22, 6, 35, "light_gray_carpet")
d.loot(24, 6, 36, "home", "west")
d.set(30, 6, 36, "smoker[facing=west]")
d.set(30, 6, 35, "water_cauldron[level=1]")
d.set(30, 6, 37, "barrel[facing=west]")
d.loot(29, 6, 37, "kitchen", "north")
d.set(27, 6, 36, "wood_fence")
d.set(27, 7, 36, "wood_pressure_plate")
seat(d, 26, 6, 36, "west")
seat(d, 28, 6, 36, "east")
for x in range(20, 28, 2):                                          # Lockers along the passage
    d.box(x, 6, 32, x, 7, 32, "barrel[facing=south]" if x % 4 else "red_concrete")
d.box(10, 6, 36, 12, 6, 36, slab("wood", top=True))                 # The station master: a desk at the gable window
d.set(10, 7, 36, "lectern[facing=north]")
d.set(12, 7, 36, "flower_pot")
seat(d, 11, 6, 35, "north")
d.set(15, 6, 37, "bookshelf")
d.set(16, 6, 37, "bookshelf")
d.set(17, 6, 37, "chiseled_bookshelf[facing=north]")
d.set(17, 6, 35, "loom[facing=west]")
for x in (14, 22, 28):
    d.set(x, under(roof, x, 36), 36, LAMP)
d.set(22, under(roof, 22, 33), 33, LAMP)

# ------------------------------------------------------------------------------------------------ Tower

T1, T2, U1, U2 = 4, 9, 22, 27
d.walls(T1, 1, U1, T2, 19, U2, lambda x, y, z: "foundation" if y < 2 else "trim" if y in (6, 13, 19) else "wall" if y < 6 else "accent" if x in (T1, T2) and z in (U1, U2) else "wall" if y < 13 else "wood")
d.box(T1, 0, U1, T2, 0, U2, "smooth_stone")
d.box(5, 1, 23, 8, 19, 26, "air")
d.box(6, 1, 24, 7, 19, 25, "accent")
RING = [(8, 26), (7, 26), (6, 26), (5, 26), (5, 25), (5, 24), (5, 23), (6, 23), (7, 23), (8, 23), (8, 24), (8, 25)]
WAYS = ["west", "north", "east", "south"]
y = 0
for i in range(1, 31):
    x, z = RING[i % 12]
    if i % 3:
        y += 1
        d.set(x, y, z, stairs("trim", WAYS[(i % 12) // 3]))
        d.set(x, y - 1, z, stairs("trim", opposite(WAYS[(i % 12) // 3]), top=True)) if y > 1 else None
    else:
        d.set(x, y, z, "trim")
TOP = y
d.box(T2, 1, 26, T2, 2, 26, "air")
d.clear(T2, 1, 26, T2, 2, 26)
d.clear(10, 1, 26, 10, 3, 28)
d.clear(11, 1, 28, 12, 3, 28)
d.box(T2, 6, 23, T2, 8, 23, "air")
d.clear(T2, 6, 23, T2, 8, 23)
d.set(T2, 6, 23, stairs("trim", "west"))
for h in (3, 9, 15):                                                # Slits that follow the stairs
    for side, plane, a in (("west", T1, 24), ("south", U2, 6), ("north", U1, 7)):
        put = pen(d, side, plane)
        for up in range(3):
            put(a, h + up + (2 if side == "north" else 0), 0, GLASS)
        put(a, h - 1 + (2 if side == "north" else 0), 1, slab("trim", top=True))
# The lookout on top
for x in range(T1 - 1, T2 + 2):
    for z in range(U1 - 1, U2 + 2):
        rim = x in (T1 - 1, T2 + 1) or z in (U1 - 1, U2 + 1)
        corner = x in (T1 - 1, T2 + 1) and z in (U1 - 1, U2 + 1)
        if (x, z) not in ((7, 26), (6, 26), (5, 26), (5, 25), (5, 24)):
            d.set(x, TOP, z, "trim" if rim else "floor")
        if rim:
            d.set(x, TOP - 1, z, stairs("trim", "south" if z == U1 - 1 else "north" if z == U2 + 1 else "east" if x < T1 else "west", top=True))
            d.box(x, TOP + 1, z, x, TOP + 1, z, RED)
            d.box(x, TOP + 2, z, x, TOP + 3, z, log("wood_beam") if corner else GLASS)
            d.set(x, TOP + 4, z, CREAM)
d.hip_roof(T1 - 2, U1 - 2, T2 + 2, U2 + 2, TOP + 5, "roof", 3)
d.box(6, TOP + 7, 24, 7, TOP + 7, 25, "roof")
d.set(6, TOP + 8, 24, LAMP)
d.set(6, TOP + 4, 24, LAMP)
d.set(6, TOP + 5, 24, "wood")
d.set(6, TOP + 6, 24, "wood")
telescope(d, 9, TOP + 1, 23, "north", step=False)
d.set(4, TOP + 1, 27, "barrel[facing=up]")
d.set(4, TOP + 2, 27, "flower_pot")
seat(d, 8, TOP + 1, 27, "south")
d.loot(9, TOP + 1, 27, "books", "west")
for x, z in ((6, 25), (6, 24), (7, 25), (8, 26)):                          # Around the hole; one steps off at its northern end
    d.set(x, TOP + 1, z, "wood_fence")

# ------------------------------------------------------------------------------------------------ Terrace

d.box(32, 0, 6, 40, 0, 36, lambda x, y, z: "wood" if (x % 4) else "paving")
for x in (33, 36, 39):
    d.box(x, -1, 6, x, -1, 15, log("wood_beam", "z"))
d.box(32, -1, 6, 40, -1, 6, "trim")
d.box(40, -1, 6, 40, -1, 15, "trim")
for z in range(6, 37):
    d.set(40, 1, z, "trim" if z % 5 == 1 else "trim_wall")
    if z % 5 == 1:
        d.set(40, 2, z, slab("trim"))
for x in range(33, 40):
    d.set(x, 1, 6, "trim" if x == 36 else "trim_wall")
d.set(36, 2, 6, LAMP)
d.set(40, 2, 16, LAMP)
d.set(40, 2, 26, LAMP)
d.box(32, 1, 6, 32, 1, 6, "trim")
for x in (34, 38):
    telescope(d, x, 1, 7, "north")
for z in (12, 19):
    telescope(d, 39, 1, z, "east")
for x, z, colour in ((36, 13, "red"), (35, 24, "red"), (37, 31, "white")):   # Tables under parasols
    d.set(x, 1, z, "wood_fence")
    d.box(x, 2, z, x, 3, z, "wood_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 4, z + dz, "red_wool" if ((dx + dz) % 2 == 0) == (colour == "red") else "white_wool")
    for dx, way in ((-1, "west"), (1, "east")):
        seat(d, x + dx, 1, z, way)
    d.set(x, 1, z + 1, slab("wood", top=True))
for z in range(28, 35, 3):
    d.set(33, 1, z, stairs("wood", "west"))
for x in (33, 34, 38, 39):
    d.set(x, 1, 36, "trim_wall")

# ------------------------------------------------------------------------------------------------ Down the struts

d.box(5, 0, 16, 8, 0, 18, "smooth_stone")
d.clear(WEST, 1, 16, WEST, 3, 16)
d.door(WEST, 1, 16, "west", open=True)
d.clear(8, 1, 16, 8, 2, 16)
for x in (6,):
    steps(d, x, LEDGE + 1, 10, "south", 6, material="polished_andesite")
    for i in range(6):
        for xx in (x - 1, x + 1):
            d.set(xx, LEDGE + 2 + i, 10 + i, BARS)
            d.set(xx, LEDGE + 1 + i, 10 + i, STEEL)
d.box(5, 1, 17, 5, 1, 18, BARS)
d.box(5, 1, 16, 5, 1, 16, BARS)
d.set(6, 0, 16, "smooth_stone")
for x in range(5, 37):                                              # The catwalk
    for z in (8, 9):
        d.set(x, LEDGE, z, GRATING if x % 5 else STEEL)
    d.set(x, LEDGE + 1, 7, BARS) if d.get(x, LEDGE + 1, 7) is None else None
    d.set(x, LEDGE, 7, STEEL)
    if x not in (6, 35, 36):
        d.set(x, LEDGE + 1, 10, BARS) if d.get(x, LEDGE + 1, 10) is None else None
        d.set(x, LEDGE, 10, STEEL)
d.set(5, LEDGE + 1, 8, BARS)
d.set(5, LEDGE + 1, 9, BARS)
for x in (12, 28):
    d.set(x, LEDGE + 1, 10, LAMP)
for z in range(7, 16):                                              # Its end, and the ledge to the store
    for x in (35, 36):
        d.set(x, LEDGE, z, GRATING if z % 4 else STEEL)
    for x in (34, 37):
        if z > 9 or x == 37:
            d.set(x, LEDGE, z, STEEL)
            d.set(x, LEDGE + 1, z, BARS)
d.box(33, -12, 9, 33, LEDGE, 9, STEEL)                              # Up from the ground below, for whoever fell
for y in range(-11, LEDGE + 1):
    d.set(34, y, 9, ladder("east"))
d.box(33, LEDGE, 8, 33, -1, 8, STEEL)
d.clear(33, LEDGE + 1, 9, 33, LEDGE + 3, 9)
for y in range(LEDGE + 1, 1):
    d.set(34, y, 8, ladder("east"))
d.set(33, 0, 8, "paving")
for x, z in ((33, 9), (34, 9), (33, 8)):
    d.set(x, 1, z, BARS)
d.set(34, 1, 7, d.get(34, 1, 7))

# The store in the rock
d.box(32, LEDGE - 1, 16, 39, -1, 22, "stone")
d.box(33, LEDGE, 17, 38, LEDGE, 21, "spruce_planks")
d.box(33, LEDGE + 1, 17, 38, LEDGE + 3, 21, "air")
d.box(33, LEDGE + 4, 17, 38, LEDGE + 4, 21, log("spruce_log", "x"))
d.box(35, LEDGE + 1, 16, 36, LEDGE + 2, 16, "air")
d.door(35, LEDGE + 1, 16, "south", "spruce", open=True)
d.set(36, LEDGE + 1, 16, "stone")
d.set(36, LEDGE + 2, 16, GLASS)
d.set(38, LEDGE + 2, 16, GLASS)
d.set(37, LEDGE + 2, 16, GLASS)
telescope(d, 37, LEDGE + 1, 17, "north", step=False)
seat(d, 37, LEDGE + 1, 18, "south", "spruce")
d.box(33, LEDGE + 1, 17, 33, LEDGE + 1, 18, "barrel[facing=east]")
d.set(33, LEDGE + 2, 17, "barrel[facing=up]")
d.set(38, LEDGE + 1, 18, "barrel[facing=up]")
d.set(38, LEDGE + 2, 18, "flower_pot")
d.loot(34, LEDGE + 1, 21, "treasure", "north")
d.set(33, LEDGE + 1, 21, "campfire[lit=false]")
d.box(36, LEDGE + 1, 20, 38, LEDGE + 1, 21, "brown_carpet")
d.bed(37, LEDGE + 1, 21, "east", "red")
d.set(36, LEDGE + 4, 19, LAMP)

# ------------------------------------------------------------------------------------------------ Yard

for z in range(30, 37):                                             # Fuel for the engine
    for y in range(1, 5):
        for x in range(1, 5):
            if (x in (1, 4)) + (y in (1, 4)) < 2:
                d.set(x, y, z, CREAM if z in (30, 36) else RED)
for z in (31, 35):
    d.box(1, 1, z, 4, 1, z, "foundation")
d.set(2, 5, 33, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.box(0, 0, 29, 5, 0, 37, "cobbles")
for z in range(31, 38):
    d.box(7, 1, z, 7, 2 if z % 3 else 3, z, log("spruce_log", "x"))
for x in (14, 26):
    d.set(x, 1, 40, stairs("wood", "north"))
d.save()
