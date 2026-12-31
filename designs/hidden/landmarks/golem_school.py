"""The school where the little machines learned their work, by copying.

  Tower   one of them, as tall as a house. Climb up inside and look out of its eyes
  Hall    a teacher's table with three things on it in a row, and six small tables where the same three things stand. Nearly
  Roof    the course: up a ramp, over a bridge, through the flap, press all the buttons, sort the chests
  Apse    where they were mended, and a hatch
"""
from workly import *

d = Design("golem_school", "Golem school", type="work", size=17, world="hidden")
COPPER, FACE = "waxed_cut_copper", "waxed_copper_block"
hall, apse = rounded(1, 3, 11, 13, 2), disc(6, 3, 3.4)
apse = {(x, z) for x, z in apse if z < 4}
body = {(x, z) for x in range(11, 16) for z in range(3, 8)}
head = rounded(10, 2, 16, 8, 1)

ground(d, lambda x, z: "floor" if (x, z) in hall | apse | body else "paving_2" if 5 <= x <= 9 and z > 13 and (x + z) % 3 == 0 else "paving" if 4 <= x <= 9 and z > 13 else
       "road" if x > 11 and 9 <= z <= 14 else "grass")

# ---------------------------------------------------------------------------- Hall and apse

fill(d, rim(apse | hall) - hall, 1, 3, "wall")
lathe(d, 6, 3, [(4, 3.9), (5, 3.5), (6, 2.6), (6.8, 1.4), (7, .6)], 4, 6, "roof")
fill(d, hall, 4, 9, None)
for x, z in hall:
    d.clear(x, 1, z, x, 9, z)
fill(d, rim(hall), 1, 4, "wall")
fill(d, {at for at in rim(hall) if (at[0] - at[1]) % 4 == 0}, 1, 4, "accent")
fill(d, hall, 5, 5, "flat_roof")
fill(d, rim(hall), 5, 5, "trim")
skirt(d, hall | apse | body, 1, only=lambda x, z: not (4 <= x <= 8 and z == 14) and x < 12)
skirt(d, hall, 5, top=True, only=lambda x, z: z > 3 and x < 11)
for x, z in rim(hall):
    d.set(x, 6, z, slab("trim") if (x + z) % 4 else "trim")

round_hole(d, 6, 1, 13, "x", foot=True, half=1, tall=4)
for x in (5, 7):
    d.set(x, 4, 13, stairs("trim", "west" if x == 5 else "east", top=True))
d.set(5, 3, 13, "air")
d.set(7, 3, 13, "air")
for x in (5, 7):
    d.blocks.pop((x, 3, 13))
for x in (3, 9):
    d.set(x, 1, 13, "air")                                           # Their own doors
    d.set(x, 1, 13, "wood_trapdoor[facing=south,half=top,open=true]")
    d.set(x, 2, 13, "trim")
    d.set(x, 3, 13, "orange_stained_glass")
for z in (6, 8, 10):
    d.set(1, 1, z, "yellow_stained_glass" if z == 8 else "wall")
    d.set(1, 2, z, "yellow_stained_glass")
for x in (4, 8):                                                     # The porch
    fern(d, x, 1, 15, 4, foot=False)
d.box(3, 5, 14, 9, 5, 15, "roof")
d.box(3, 5, 16, 9, 5, 16, stairs("roof", "north"))
for z in (14, 15):
    d.set(2, 5, z, stairs("roof", "east"))
    d.set(10, 5, z, stairs("roof", "west"))
d.set(6, 4, 15, "bell[attachment=ceiling,facing=south]")

# The teacher's table, and the pupils'
MODEL = ("lever[face=floor,facing=north]", "flower_pot", "yellow_candle[candles=3,lit=true]")
COPIES = {(2, 7): MODEL, (8, 7): MODEL, (2, 9): (MODEL[0], "flower_pot", "yellow_candle[candles=2,lit=false]"), (8, 9): MODEL[::-1],
          (2, 11): ("flower_pot", "flower_pot", "flower_pot"), (8, 11): (MODEL[0], "potted_torchflower", None)}
for (x, z), things in COPIES.items():
    for i, thing in enumerate(things):
        d.set(x + i, 1, z, slab("wood"))
        d.set(x + i, 2, z, thing)
for x, z in ((3, 8), (9, 8), (9, 10), (3, 10)):
    d.set(x, 1, z, "brown_carpet")
d.box(4, 1, 4, 8, 1, 5, "wood")
for x in (3, 9):
    for z in (4, 5):
        d.set(x, 1, z, stairs("wood", "east" if x == 3 else "west"))
for x in (4, 5, 6, 7, 8):
    if x != 6:
        d.set(x, 1, 6, stairs("wood", "north"))
d.set(6, 1, 6, stairs("wood", "north"))
for i, thing in enumerate(MODEL):
    d.set(5 + i, 2, 5, "wood_slab[type=top]")
    d.set(5 + i, 3, 5, thing)
d.set(9, 1, 6, "lectern[facing=south,has_book=true]")
d.set(2, 1, 5, "waxed_copper_chest[facing=east]")
d.set(2, 1, 12, "barrel[facing=up]")
for z, block in ((6, "yellow"), (8, "orange"), (10, "brown")):
    d.set(10, 3, z, f"{block}_wall_banner[facing=west]")
for x, z in ((4, 8), (8, 8), (4, 11), (8, 11)):
    d.set(x, 4, z, BULB)
for x in range(2, 11):
    if x not in (4, 8):
        put(d, x, 4, 9, "wood_beam[axis=x]")
d.life(9, 1, 8, "copper_golem")
for x, z, axis in ((10, 12, "x"), (9, 12, "x")):                     # Mallets of wood, so that nothing breaks
    d.set(x, 1, z, "wood_fence")
    d.set(x, 2, z, f"wood_log[axis={axis}]" if x == 10 else "wood_trapdoor[facing=north,half=bottom,open=false]")
d.set(11, 2, 10, "yellow_stained_glass")
d.set(11, 2, 11, "yellow_stained_glass")

# The apse: the mending room, behind the wall of the hall
d.box(2, 1, 3, 10, 4, 3, "wall")
d.clear(4, 1, 3, 4, 3, 3)
d.clear(3, 1, 2, 9, 3, 2)
for x, z in inner(apse | hall) - hall:
    d.clear(x, 1, z, x, 3, z)
for x, z in rim(apse | hall) - hall:
    d.box(x, 1, z, x, 3, z, "wall")
d.set(5, 1, 1, "smithing_table")
d.set(6, 1, 1, "wood_slab[type=top]")
d.set(6, 2, 1, "waxed_copper_golem_statue[facing=south,copper_golem_pose=sitting]")
d.set(7, 1, 1, "honeycomb_block")
d.set(7, 2, 1, "candle[candles=2,lit=true]")
d.set(5, 2, 1, "waxed_lightning_rod[facing=up]")
d.set(6, 2, 0, "orange_stained_glass")
d.set(6, 3, 0, "orange_stained_glass")
d.loot(8, 1, 2, "workshop", "west")
d.set(6, 4, 2, BULB)
cellar(d, {(x, z) for x in range(4, 9) for z in range(5, 9)}, -3, -1, "foundation", "cobbles")
cellar(d, {(6, 2), (6, 3), (6, 4)}, -3, -1, "foundation", "cobbles")
shaft(d, 6, 2, -3, "south")
d.box(6, -3, 5, 6, -2, 5, "air")
d.loot(4, -3, 8, "vault", "east")
for i, x in enumerate((5, 6, 7, 8)):                                 # Those who never quite got it, kept anyway
    d.set(x, -3, 8, f"waxed_{('exposed', 'weathered', 'oxidized', 'exposed')[i]}_copper_golem_statue[facing=north,copper_golem_pose={('standing', 'star', 'sitting', 'running')[i]}]")
d.set(4, -3, 5, "yellow_carpet")
d.set(8, -3, 5, "barrel[facing=up]")
d.set(8, -2, 5, "candle[candles=3,lit=true]")
d.set(6, 0, 7, BULB)

# ---------------------------------------------------------------------------- The big one

fill(d, body, 1, 8, None)
for x, z in body:
    d.clear(x, 6, z, x, 13, z)
fill(d, rim(body), 1, 8, lambda x, y, z: FACE if y == 4 else COPPER)
fill(d, head, 9, 13, None)
for x, z in head:
    d.clear(x, 9, z, x, 13, z)
fill(d, head, 9, 9, COPPER)
fill(d, rim(head), 9, 13, COPPER)
fill(d, head, 13, 13, COPPER)
for x, z in inner(head):
    d.set(x, 14, z, slab(COPPER))
for x, z in rim(inner(head)):
    d.set(x, 14, z, stairs(COPPER, "south" if z == 3 else "north" if z == 7 else "east" if x == 11 else "west"))
d.box(12, 14, 4, 14, 14, 6, COPPER)
for x in (3, 9):
    d.set(x, 3, 4, f"{'orange' if x == 3 else 'yellow'}_wall_banner[facing=south]")
d.set(13, 15, 5, "waxed_lightning_rod[facing=up]")
d.set(13, 16, 5, "waxed_copper_block")
for x in (11, 12, 14, 15):                                           # Eyes, a nose, a mouth
    for y in (11, 12):
        d.set(x, y, 8, "black_stained_glass" if x in (12, 14) and y == 11 else "orange_stained_glass")
d.set(13, 12, 9, stairs(COPPER, "north"))
d.set(13, 11, 9, COPPER)
d.set(13, 10, 9, stairs(COPPER, "north", top=True))
for x in (11, 12, 14, 15):
    d.set(x, 9, 8, "waxed_exposed_cut_copper")
d.set(13, 9, 8, "waxed_exposed_cut_copper")
for z in (4, 6):
    d.set(16, 11, z, "orange_stained_glass")
    d.set(10, 11, z, "orange_stained_glass")
d.set(13, 6, 7, "waxed_copper_bulb[lit=true]")
d.set(12, 6, 7, "waxed_chiseled_copper")
d.set(14, 6, 7, "waxed_chiseled_copper")
for x in (16,):                                                      # An arm at its side, a hand on the roof, feet
    d.box(x, 4, 4, x, 8, 6, COPPER)
    d.box(x, 3, 4, x, 3, 6, FACE)
    d.box(x, 2, 5, x, 2, 6, FACE)
d.box(10, 7, 6, 10, 8, 8, COPPER)
d.box(10, 6, 8, 10, 7, 9, FACE)
for x in (11, 12, 14, 15):
    d.set(x, 1, 8, FACE)
    d.set(x, 1, 9, stairs(COPPER, "north"))
d.set(13, 2, 7, "orange_stained_glass")
d.set(13, 3, 7, "orange_stained_glass")
# Up through the body
d.box(12, 1, 4, 14, 12, 6, None)
d.clear(12, 1, 4, 14, 8, 6)
d.box(13, 1, 5, 13, 8, 5, "wood_beam[axis=y]")
for y in (3, 8):
    d.set(13, y, 5, BULB)
d.clear(11, 1, 5, 11, 2, 5)
for x, y, z, side in ((12, 1, 4, "north"), (13, 2, 4, "east"), (14, 3, 4, "east"), (14, 4, 5, "south"), (14, 5, 6, "south"),
                      (12, 6, 5, "north"), (12, 7, 4, "north"), (13, 8, 4, "east"), (14, 9, 4, "east")):
    d.set(x, y, z, stairs("wood", side))
d.set(13, 5, 6, "wood")
d.set(12, 5, 6, "wood")
for x, z in ((12, 4), (13, 4), (12, 5)):
    d.clear(x, 9, z, x, 9, z)
d.clear(11, 6, 6, 11, 7, 6)
d.clear(10, 6, 6, 10, 7, 6)
d.set(10, 5, 6, "trim")
d.set(11, 5, 6, "trim")
d.set(10, 8, 6, COPPER)
for x, z in ((12, 6), (13, 6), (11, 6)):
    put(d, x, 9, z, COPPER)
# In its head
for x in (12, 14):
    seat(d, x, 10, 7, "south")
d.set(13, 10, 7, "note_block")
d.set(13, 11, 7, "lever[face=floor,facing=south]")
d.set(11, 10, 3, "wood_fence")
d.set(11, 10, 4, "wood_fence")
d.set(11, 10, 5, "wood_fence")
d.set(12, 10, 3, "wood_fence")
d.set(13, 10, 3, "wood_fence")
d.loot(15, 10, 3, "home", "west")
d.set(15, 10, 5, "yellow_wool")
d.set(15, 10, 6, "orange_wool")
d.set(15, 10, 4, "bookshelf")
d.set(13, 12, 5, BULB)
d.set(14, 10, 5, "brown_carpet")
d.set(14, 10, 6, "yellow_carpet")

# ---------------------------------------------------------------------------- The course on the roof

TRACK = [(9, z) for z in range(8, 13)] + [(x, 12) for x in range(8, 2, -1)] + [(3, z) for z in range(11, 4, -1)] + [(x, 5) for x in range(4, 9)]
for x, z in TRACK:
    d.set(x, 5, z, "yellow_terracotta")
for x, y, z, block in ((9, 6, 8, "light_weighted_pressure_plate"),
                       (9, 6, 10, slab("wood")), (9, 6, 11, "wood"), (9, 6, 12, "wood"), (8, 6, 12, "wood"), (7, 7, 12, slab("wood")), (6, 7, 12, slab("wood")), (5, 7, 12, slab("wood")),
                       (4, 6, 12, "wood"), (3, 6, 12, stairs("wood", "east")),
                       (3, 6, 10, "wood_fence_gate[facing=north,open=true]"), (2, 6, 10, "wood_fence"), (4, 6, 10, "wood_fence"), (4, 7, 10, button("stone")), (2, 7, 10, button("wood")),
                       (3, 6, 8, slab("wood")), (3, 6, 7, stairs("wood", "south")), (2, 6, 7, "wood_fence"), (2, 7, 7, "lever[face=floor,facing=north]"),
                       (4, 6, 5, "wood_pressure_plate"), (6, 6, 5, "stone_pressure_plate"),
                       (8, 6, 5, "waxed_copper_chest[facing=south]"),
                       (5, 6, 8, "wood_fence"), (5, 7, 8, button("wood")), (7, 6, 8, "wood_fence"), (7, 7, 8, button("stone")), (6, 6, 9, "wood_fence"), (6, 7, 9, button("wood")),
                       (6, 6, 7, "target")):
    d.set(x, y, z, block)
d.set(7, 5, 12, "orange_terracotta")
d.set(6, 5, 12, "orange_terracotta")
d.set(5, 5, 12, "orange_terracotta")
d.loot(6, 6, 4, "workshop", "south")
d.set(5, 6, 4, "barrel[facing=south]")
d.set(4, 6, 4, "barrel[facing=south]")
d.life(5, 6, 10, "copper_golem")
seat(d, 7, 6, 10, "west")
for x, z in ((1, 5), (1, 11), (3, 13), (9, 13), (1, 8)):
    d.set(x, 6, z, "moss_block")
    d.set(x, 7, z, BLOOM if x + z != 9 else LEAVES)
for x, z, n in ((0, 5, 4), (0, 11, 4), (0, 8, 3), (0, 6, 2), (2, 15, 3), (10, 15, 2)):
    hang(d, x, 4, z, n)

# ---------------------------------------------------------------------------- The yard: for beginners

for x, z, block in ((13, 11, slab("wood")), (14, 11, "wood"), (15, 11, slab("wood")), (14, 13, "wood_fence"), (15, 14, "orange_wool"),
                    (12, 14, "wood_slab"), (16, 13, "yellow_wool"), (16, 10, "waxed_copper_chest[facing=west]")):
    d.set(x, 1, z, block if block != "wood_slab" else slab("wood"))
d.set(14, 2, 13, button("stone"))
d.set(16, 1, 14, "brown_wool")
d.set(16, 2, 14, "yellow_wool_slab")
for x, z in ((11, 15), (12, 16), (13, 16), (15, 16), (16, 16), (0, 14), (0, 16), (1, 15), (0, 1), (1, 1), (2, 0), (10, 0), (12, 1), (14, 0), (16, 1), (16, 8)):
    put(d, x, 1, z, BLOOM if (x + z) % 3 else LEAVES)
for x, z in ((2, 14), (1, 16), (14, 16), (11, 0), (15, 1), (0, 0), (0, 2), (9, 0), (16, 0)):
    put(d, x, 1, z, ("fern", "torchflower", "short_grass")[(x * 2 + z) % 3])
lamp(d, 10, 16)
d.life(13, 1, 12, "copper_golem")
for z, head_ in ((9, "wood_log[axis=z]"), (13, "wood_slab[type=bottom]")):
    d.set(12, 1, z, "wood_fence")
    d.set(12, 2, z, head_)
d.save()
