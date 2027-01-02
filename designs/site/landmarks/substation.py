"""The end of the line, at the edge of the city: six wires come down over the gate, and two pairs go on from wooden poles into the streets.

  North   poles for the city's own wires | a small gate to the street | the back of the house, its coal and its garden
  Middle  the transformer behind its walls, at rest | the house of the switches, with a hall as high as a chapel
  South   the portal, six insulators in a row, the gate on the east side
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design, log

d = Design("substation", "Substation", size=31, entrance=25, world="site")
WIRES = (6, 9, 12, 18, 21, 24)
BEAM = 15

# ------------------------------------------------------------------------------------------------ Ground
d.box(0, 0, 0, 30, 0, 30, "gravel")
d.box(0, -1, 0, 30, -1, 30, "stone")
d.box(15, 0, 0, 30, 0, 19, "paving")
d.box(23, 0, 19, 27, 0, 30, "cobbles")
d.box(13, 0, 0, 14, 0, 22, "paving")
d.box(13, 0, 21, 24, 0, 22, "paving")
d.box(1, 0, 1, 11, 0, 4, "grass")

# ------------------------------------------------------------------------------------------------ The portal
for x in (3, 15, 28):
    column(d, x, 27, BEAM - 1, ladder=x == 3)
high_walk(d, [(x, 27) for x in range(3, 29)], BEAM, [(3, 27), (15, 27), (28, 27)])
for n, x in enumerate(WIRES):
    string(d, x, BEAM, 28, "south", 2, n)
    string(d, x, BEAM, 26, "north", 2)

# Down to a row of insulators, and along a bar to the transformer
d.box(5, 9, 20, 18, 9, 20, TUBE)
for x in (6, 9, 12, 18):
    support(d, x, 20, 8, 4)
    wire(d, x, BEAM - 1, 23, x, 10, 20)
d.box(18, BEAM, 23, 24, BEAM, 23, TUBE)                           # The three on the east side join up first, high over the doors
tips, great = transformer(d, 4, 7)
for x, y, z in tips:                                              # To the house go three thick tubes through the wall
    d.set(x, y, z, STEEL)
gx, gy, gz = great
d.set(gx, gy, gz, STEEL)
d.box(gx, gy + 1, gz, gx, gy + 1, gz, "iron_chain[axis=y]")
wire(d, gx, gy + 1, gz + 1, gx, 10, 20)
for x in (1, 12):
    d.box(x, 1, 6, x, 9, 17, "wall")
    d.box(x, 1, 6, x, 1, 17, "foundation")
    for z in (6, 17):
        d.box(x, 2, z, x, 9, z, "accent")
    d.box(x, 10, 6, x, 10, 17, slab("trim"))
d.box(12, 1, 11, 12, 2, 11, "air")
ty = tips[0][1]
d.box(4, ty, 8, 14, ty, 8, TUBE)
for x, y, z in tips:
    d.set(x, ty, 8, STEEL)
d.box(12, 9, 8, 12, ty, 8, CLAY)
d.box(12, 11, 8, 12, ty - 1, 8, DISC)

# ------------------------------------------------------------------------------------------------ The house
X1, Z1, X2, Z2 = 15, 3, 28, 17
TOP = 11
d.box(X1, 0, Z1, X2, 0, Z2, "foundation")
d.box(X1 + 1, 0, Z1 + 1, X2 - 1, 0, Z2 - 1, lambda x, y, z: "polished_diorite" if (x + z) % 2 else "polished_andesite")
d.walls(X1, 1, Z1, X2, TOP, Z2, "wall")
d.walls(X1, 1, Z1, X2, 2, Z2, "foundation")
d.walls(X1 + 1, 1, Z1 + 1, X2 - 1, TOP, Z2 - 1, WHITE)
d.walls(X1 + 1, 1, Z1 + 1, X2 - 1, 1, Z2 - 1, BLUE)
d.box(X1 + 1, TOP, Z1 + 1, X2 - 1, TOP, Z2 - 1, "flat_roof")
d.box(X1 + 1, TOP - 1, Z1 + 1, X2 - 1, TOP - 1, Z2 - 1, WHITE)
# Piers outside, a cornice and a parapet
for side, plane, marks in (("south", Z2, (15, 19, 24, 28)), ("north", Z1, (15, 19, 24, 28)), ("west", X1, (3, 7, 12, 17)), ("east", X2, (3, 8, 12, 17))):
    dx, dz = SIDES[side]
    lo, hi = (Z1, Z2) if dx else (X1, X2)
    for a in range(lo, hi + 1):
        at = (plane + dx, a) if dx else (a, plane + dz)
        pier = a in marks
        if pier:
            d.box(at[0], 1, at[1], at[0], TOP - 1, at[1], "accent")
            d.box(at[0], 1, at[1], at[0], 2, at[1], "foundation")
        d.set(at[0], TOP, at[1], "trim" if pier else stairs("trim", opposite(side), top=True))
        d.set(at[0], TOP + 1, at[1], slab("trim"))
    for a in range(lo, hi + 1):
        at = (plane, a) if dx else (a, plane)
        d.set(at[0], TOP + 1, at[1], "wall" if a not in marks else "accent")
        d.set(at[0], TOP + 2, at[1], slab("trim"))
# A stepped gable over the great doors, with the sign
for w, y in ((5, 2), (5, 3), (4, 4), (4, 5), (3, 6), (2, 7)):
    d.box(21 - w, TOP + y, Z2, 22 + w, TOP + y, Z2, "wall")
    d.set(21 - w, TOP + y + 1, Z2, slab("trim"))
    d.set(22 + w, TOP + y + 1, Z2, slab("trim"))
d.box(20, TOP + 8, Z2, 23, TOP + 8, Z2, "trim")
d.set(21, TOP + 7, Z2, LAMP)
d.set(22, TOP + 7, Z2, LAMP)
d.box(18, TOP + 2, Z2, 24, TOP + 6, Z2, WHITE)
for i in range(3):
    d.box(19 + 2 * i, TOP + 3, Z2, 19 + 2 * i, TOP + 3 + i, Z2, BLUE)


def tall(side, plane, a1, a2, y1, y2):
    """A high window through both skins, with an arch and a sill."""
    dx, dz = SIDES[side]
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            x, z = (plane, a) if dx else (a, plane)
            d.set(x, y, z, "air")
            d.set(x - dx, y, z - dz, BARS if (y - y1) % 3 == 2 else "glass_pane")
        x, z = (plane, a) if dx else (a, plane)
        d.set(x, y1 - 1, z, "trim")
        if d.get(x + dx, y1 - 1, z + dz) is None:
            d.set(x + dx, y1 - 1, z + dz, slab("trim", top=True))
        low, high = ("north", "south") if dx else ("west", "east")
        if a in (a1, a2) and a2 > a1:
            d.set(x, y2, z, stairs("trim", low if a == a1 else high, top=True))


tall("south", Z2, 16, 18, 4, 9)
tall("south", Z2, 25, 27, 4, 9)
tall("east", X2, 13, 16, 4, 9)
tall("east", X2, 9, 11, 4, 9)
tall("east", X2, 4, 7, 7, 9)
tall("east", X2, 4, 7, 2, 4)
tall("west", X1, 13, 16, 4, 9)
tall("west", X1, 8, 11, 7, 9)
tall("north", Z1, 16, 18, 7, 9)
tall("north", Z1, 20, 23, 7, 9)
tall("north", Z1, 25, 27, 7, 9)
tall("north", Z1, 25, 27, 2, 4)
# The doors, tall enough for a transformer on rollers: one leaf shut, one pushed open
d.box(20, 1, Z2 - 1, 23, 7, Z2, "air")
for x in (20, 21):
    d.box(x, 1, Z2, x, 6, Z2, "wood")
    d.set(x, 3, Z2 + 1, "wood_trapdoor[facing=south,half=bottom,open=true]")
    d.set(x, 5, Z2 + 1, "wood_trapdoor[facing=south,half=bottom,open=true]")
for z in (Z2 - 3, Z2 - 2):
    d.box(24, 1, z, 24, 6, z, "wood")
d.box(20, 7, Z2, 23, 7, Z2, "glass_pane")
d.box(19, 8, Z2 + 1, 24, 8, Z2 + 1, slab("trim"))
for x in (19, 24):
    d.set(x, 7, Z2 + 1, LAMP)
d.box(19, 0, Z2 + 1, 24, 0, Z2 + 1, "trim")
# Rails on which the transformers were rolled in
for x in (21, 22):
    d.box(x, 0, Z2 - 4, x, 0, 20, "polished_deepslate")

# ------------------------------------------------------------------------------------------------ The hall, and the switch in it
F2 = 5
d.box(X1 + 2, F2, Z1 + 2, X2 - 2, F2, 8, "floor")                  # The gallery and the attendant's rooms lie behind
d.box(X1 + 2, 1, 8, X2 - 2, TOP - 2, 8, WHITE)
d.box(X1 + 2, 1, 8, X2 - 2, 1, 8, BLUE)
# A wall of white stone, seven wide, and the great knife switch on it, as high as three men
d.box(18, 1, 9, 25, 1, 9, "polished_deepslate")
d.box(18, 2, 9, 25, 8, 9, "polished_diorite")
d.walls(18, 2, 9, 25, 8, 9, lambda x, y, z: "polished_deepslate" if x in (18, 25) or y == 8 else None)
d.box(18, 9, 9, 25, 9, 9, slab("polished_deepslate"))
for x in (20, 23):                                                # Two blades of copper, standing open
    d.set(x, 2, 10, "waxed_copper_block")
    d.set(x, 3, 10, "waxed_cut_copper_stairs[facing=north,half=bottom]")
    d.set(x, 6, 10, "waxed_copper_block")
    d.set(x, 7, 10, "waxed_copper_block")
    d.set(x, 2, 11, "waxed_cut_copper")
    d.set(x, 3, 11, "waxed_cut_copper")
    d.set(x, 4, 12, "waxed_cut_copper")
    d.set(x, 5, 12, "waxed_cut_copper")
    d.set(x, 1, 11, "polished_deepslate")
    d.set(x, 1, 10, "polished_deepslate")
d.box(20, 6, 12, 23, 6, 12, log("wood_beam", "x"))                 # The bar that joins them, where one would pull
d.box(21, 5, 12, 22, 5, 12, None)
d.box(21, 1, 10, 22, 1, 10, "polished_deepslate")
d.set(21, 2, 10, BLUE)
d.set(22, 2, 10, BLUE)
d.set(21, 2, 11, "lever[face=wall,facing=south]")
d.set(22, 2, 11, None)
d.mark(21, 2, 11, "switch", "south", 5)
for x in (19, 24):                                                # Gauges
    for y in (4, 6):
        d.set(x, y, 9, "observer[facing=south]")
    d.set(x, 7, 10, LAMP)
for x in (21, 22):
    d.set(x, 7, 9, "observer[facing=south]")
d.box(21, 3, 10, 22, 3, 10, None)
# Cabinets along the west wall, the log at its desk, the last guard's corner
for z in (10, 11, 12):
    d.box(17, 1, z, 17, 3, z, lambda x, y, z: GREY if y == 1 else STEEL if y == 3 else "observer[facing=east]" if z % 2 else "dispenser[facing=east]")
    d.set(17, 4, z, slab("smooth_stone"))
d.set(26, 1, 14, stairs("wood", "east", top=True))
d.set(26, 1, 13, stairs("wood", "east", top=True))
d.set(26, 2, 13, "flower_pot")
d.set(25, 1, 13, stairs("wood", "west"))
d.loot(26, 1, 11, "office", "west")
d.set(26, 1, 10, "bookshelf")
d.set(17, 1, 14, "anvil[facing=north]")
d.loot(17, 1, 15, "tools", "east")
for x, z in ((20, 13), (23, 13)):
    d.box(x, 9, z, x, 9, z, "iron_chain[axis=y]")
    d.set(x, 8, z, LAMP)
# A crane beam over the rails
d.box(17, 9, 15, 26, 9, 15, "yellow_concrete")
d.set(22, 8, 15, GREY)
d.box(22, 6, 15, 22, 7, 15, CHAIN)

# Behind the wall: ground floor store and workshop, stairs, and the attendant's home above
d.box(17, 1, 5, 26, 4, 7, None)
d.clear(17, 1, 8, 17, 2, 8)
d.clear(26, 1, 8, 26, 2, 8)
d.box(17, 1, 8, 17, 2, 8, "air")
d.box(26, 1, 8, 26, 2, 8, "air")
d.flight(19, 1, 5, "east", 5, material="polished_andesite", under="polished_andesite")
d.box(18, F2 + 1, 6, 23, F2 + 1, 6, BARS)
d.box(18, F2 + 1, 5, 18, F2 + 1, 5, BARS)
d.set(17, 1, 5, "barrel[facing=up]")
d.set(17, 2, 5, "barrel[facing=east]")
d.set(25, 1, 5, "crafting_table")
d.set(26, 1, 5, "blast_furnace[facing=west,lit=false]")
d.set(24, 1, 5, "grindstone[face=floor,facing=north]")
d.set(22, 4, 7, LAMP)
d.clear(26, F2 + 1, 8, 26, F2 + 2, 8)
d.clear(17, F2 + 1, 8, 17, F2 + 2, 8)
# Two galleries in the hall, to reach the high windows and look the switch in the face
for x, inner, side in ((17, 18, "east"), (26, 25, "west")):
    d.box(x, F2, 9, x, F2, 15, GRATE)
    d.box(inner, F2, 10, inner, F2, 15, STEEL)
    d.box(inner, F2 + 1, 10, inner, F2 + 1, 15, plate(side))
d.set(26, F2 + 1, 15, stairs("wood", "south"))
d.set(17, F2 + 1, 15, "barrel[facing=up]")
# The attendant's home, one room deep: bed, stove, a table at the window
U = F2 + 1
d.bed(17, U, 6, "north", "light_blue") if d.get(17, U, 5) is None else None
d.set(25, U, 5, "smoker[facing=south,lit=false]")
d.box(25, U + 1, 5, 25, TOP, 5, "stone_brick_wall")
d.box(25, TOP + 1, 5, 25, TOP + 3, 5, "stone_brick_wall")
d.set(24, U, 7, "wood_fence")
d.set(24, U + 1, 7, "light_blue_carpet")
d.set(23, U, 7, stairs("wood", "west"))
d.set(22, U, 7, "bookshelf")
d.set(21, U, 7, "bookshelf")
d.set(21, U + 1, 7, "jukebox")
d.set(22, U + 1, 7, "potted_fern")
d.loot(20, U, 7, "home", "north")
d.set(19, U, 7, "loom[facing=north]")
d.set(21, TOP - 2, 6, LAMP)
d.box(18, TOP - 2, 7, 20, TOP - 2, 7, None)
# Up to the roof, where he grew things and watched the line come in
for y in range(U, TOP + 1):
    d.set(26, y, 5, "ladder[facing=west]")
d.box(27, U, 5, 27, TOP, 5, WHITE)
for x in range(17, 21):
    d.set(x, TOP + 1, 5, "wood_trapdoor[facing=north,half=bottom,open=true]")
    d.set(x, TOP + 1, 4, "moss_block")
    d.set(x, TOP + 2, 4, ("sweet_berry_bush[age=3]", "fern", "poppy", "sweet_berry_bush[age=2]")[x - 17])
d.set(23, TOP + 1, 12, stairs("wood", "north"))
d.set(22, TOP + 1, 12, "barrel[facing=up]")
d.set(22, TOP + 2, 12, "flower_pot")
d.box(26, TOP + 1, 14, 26, TOP + 2, 15, "waxed_weathered_copper")
d.set(26, TOP + 3, 14, slab("smooth_stone"))
d.set(26, TOP + 3, 15, slab("smooth_stone"))

# ------------------------------------------------------------------------------------------------ The city's own wires
poles(d, 7, 1, (0, 1), "north")
poles(d, 21, 1, (2, 3), "north")
for x in (4, 10):
    wire(d, x, ty - 1, 7, x, 9, 2)
for x in (18, 24):                                                # Out of the back wall through porcelain
    d.set(x, 9, 3, CLAY)
    d.set(x, 9, 2, DISC)

# ------------------------------------------------------------------------------------------------ Garden, coal, fence
d.tree(2, 1, 3, 5, 1.9)
for x, block in ((5, "pumpkin"), (7, "melon"), (8, "pumpkin")):
    d.set(x, 1, 4, block)
d.set(11, 1, 4, stairs("wood", "east"))
d.set(11, 1, 3, stairs("wood", "east"))
d.set(1, 1, 19, "barrel[facing=up]")
d.loot(2, 1, 19, "warehouse", "south")
drum(d, 1, 1, 23, "x")
d.set(5, 1, 22, slab("spruce"))
d.set(6, 1, 22, slab("spruce"))
d.box(6, 2, 22, 6, 4, 22, lambda x, y, z: CLAY if y % 2 else DISC)
ring = [(x, 30) for x in range(0, 22)] + [(x, 30) for x in range(28, 31)] + [(30, z) for z in range(29, -1, -1)] + [(x, 0) for x in range(29, 15, -1)] + [(x, 0) for x in range(11, -1, -1)] + [(0, z) for z in range(1, 30)]
barrier(d, [at for at in ring if d.get(at[0], 1, at[1]) is None])
for x, z in ((22, 30), (28, 30)):                                  # Gate posts like the house
    d.box(x, 1, z, x, 4, z, "accent")
    d.set(x, 1, z, "foundation")
    d.set(x, 5, z, LAMP)
    d.set(x, 6, z, slab("trim"))
for x, z in ((12, 0), (15, 0)):
    d.box(x, 1, z, x, 3, z, "accent")
    d.set(x, 4, z, slab("trim"))
for z in (26, 27, 28, 29):                                         # One leaf of it, swung open
    d.box(23, 1, z, 23, 3, z, POST if z in (26, 29) else BARS)
d.mark(13, 1, 0, "path", "north")
d.save()
