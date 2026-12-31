"""The lookout: one turn of stairs round a striped mast, and at the top a bell, a bed that hangs on chains, and a lamp for whoever is still out there.

Everything stands on seven by seven blocks. Between its four thin legs the stairs hang free, so that light falls through the tower.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_bell", "Bell tower", type="villager_hut", size=7, world="outpost")
E = d.size - 1

# ---------------------------------------------------------------- what holds it up

for x in (1, 5):
    d.box(x, -1, 0, x, -1, E, log("wood_beam", "z")), d.box(x, -5, E, x, -2, E, "wood_log[axis=y]")
    for z in range(1, E):                                           # one half block down for every block
        half = -4 - (z - 1)
        if half % 2 == 0:
            d.set(x, half // 2, z, "wood")
        else:
            d.set(x, half // 2, z, slab("wood", True)), d.set(x, half // 2 + 1, z, slab("wood"))
d.box(0, -1, 1, 6, -1, 1, log("wood_beam", "x")), d.box(0, -1, 5, 6, -1, 5, log("wood_beam", "x"))
d.box(3, -3, 3, 3, -1, 3, "wood_log[axis=y]"), d.box(2, -3, 3, 4, -3, 3, log("wood_beam", "x")), d.set(3, -4, 3, "iron_chain[axis=y]"), d.set(3, -5, 3, "lantern[hanging=true]")
d.box(5, -4, 0, 5, -2, 0, "iron_chain[axis=y]"), d.set(5, -5, 0, "decorated_pot[facing=south]")

# ---------------------------------------------------------------- the deck

for x in range(7):
    for z in range(7):
        d.set(x, 0, z, "wood" if (x + z // 2) % 3 else "floor")
d.box(0, 1, 0, 6, 1, 0, "wood_fence"), d.box(0, 1, 0, 0, 1, 6, "wood_fence"), d.box(6, 1, 0, 6, 1, 6, "wood_fence")
d.box(0, 1, 2, 0, 1, 3, "light_blue_concrete"), d.set(6, 1, 4, "yellow_concrete")
d.box(0, 2, 2, 0, 2, 3, "iron_bars"), d.set(6, 2, 4, "iron_bars")
d.box(0, 2, 6, 0, 2, 6, "lantern[hanging=false]"), d.set(6, 2, 6, "lantern[hanging=false]")

# ---------------------------------------------------------------- four legs, a mast, and the stairs round it

FLOOR = 9
for x in (1, 5):
    for z in (1, 5):
        d.box(x, 1, z, x, FLOOR - 1, z, "wood_log[axis=y]")
for y in range(1, 14):
    d.set(3, y, 3, ("red_concrete", "white_concrete")[(y - 1) // 2 % 2])
STEPS = [(3, 4, "east"), (4, 4, "north"), (4, 3, "north"), (4, 2, "west"), (3, 2, "west"), (2, 2, "south"), (2, 3, "south"), (2, 4, "east")]
for i, (x, z, facing) in enumerate(STEPS):
    y = i + 1
    d.set(x, y, z, stairs("wood", facing))
    for ox, oz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
        if i and (ox in (1, 5) or oz in (1, 5)):
            d.set(ox, y, oz, slab("wood", True)), d.set(ox, y + 1, oz, "wood_fence")

# ---------------------------------------------------------------- the crow's nest

for x in range(7):
    for z in range(7):
        edge = x in (0, 6) or z in (0, 6)
        corner = x in (0, 6) and z in (0, 6)
        if (x, z) in ((2, 2), (2, 3), (2, 4), (3, 3)):
            continue
        d.set(x, FLOOR, z, "wood" if edge else "floor")
        if edge:
            d.set(x, FLOOR + 1, z, "wood_fence"), d.set(x, FLOOR + 4, z, None)
        if corner:
            d.box(x, FLOOR + 1, z, x, FLOOR + 3, z, "wood_fence")
for x, z, facing in ((0, 1, "east"), (0, 5, "east"), (6, 1, "west"), (6, 5, "west"), (1, 0, "south"), (5, 0, "south"), (1, 6, "north"), (5, 6, "north")):
    d.set(x, FLOOR - 1, z, stairs("wood", facing, True))
# railing round the hole
for x, z in ((1, 2), (1, 3), (1, 4), (2, 1), (2, 5), (3, 2)):
    d.set(x, FLOOR + 1, z, "wood_fence")
# out of the wind: boards and windows round the bed
d.box(3, 10, 0, 5, 10, 0, "wall"), d.box(3, 12, 0, 5, 12, 0, "wood"), d.box(4, 11, 0, 5, 11, 0, "glass_pane"), d.set(3, 11, 0, "accent")
d.box(6, 10, 1, 6, 10, 3, "wall"), d.box(6, 12, 1, 6, 12, 3, "wood"), d.set(6, 11, 1, "light_blue_stained_glass_pane"), d.set(6, 11, 2, "glass_pane"), d.set(6, 11, 3, "accent")

# the roof, and in the middle of it the lamp
for ring, y in ((0, 13), (1, 14)):
    a, b = ring, 6 - ring
    for i in range(a, b + 1):
        d.set(i, y, a, stairs("roof", "south")), d.set(i, y, b, stairs("roof", "north"))
    for i in range(a + 1, b):
        d.set(a, y, i, stairs("roof", "east")), d.set(b, y, i, stairs("roof", "west"))
d.box(2, 14, 2, 4, 14, 4, "roof"), d.set(4, 14, 5, stairs("waxed_weathered_cut_copper", "north")), d.set(5, 14, 4, stairs("waxed_weathered_cut_copper", "west"))
for x in (2, 3, 4):
    for z in (2, 3, 4):
        d.set(x, 15, z, "shroomlight" if x == z == 3 else "wood_fence" if x != 3 and z != 3 else "yellow_stained_glass")
        d.set(x, 16, z, slab("roof"))

# ---------------------------------------------------------------- up there: the bell, the bed on chains, a spyglass

d.box(1, 13, 5, 5, 13, 5, log("wood_beam", "x")), d.set(3, 12, 5, "bell[attachment=ceiling,facing=south]")
d.box(1, 13, 2, 5, 13, 2, log("wood_beam", "x"))
d.bed(5, 10, 2, "north", "light_blue"), d.box(5, 11, 1, 5, 13, 1, "iron_chain[axis=y]"), d.box(5, 11, 2, 5, 12, 2, "iron_chain[axis=y]")
d.set(4, 10, 1, "note_block"), d.set(4, 11, 1, "white_candle[candles=2,lit=true]"), d.loot(5, 10, 5, "home", "west")
d.set(4, 10, 2, "yellow_carpet"), d.set(4, 10, 3, "yellow_carpet")
d.set(1, 10, 1, "wood_fence"), d.set(1, 11, 1, "lightning_rod[facing=west]"), d.set(1, 10, 5, "note_block"), d.set(1, 11, 5, "potted_red_tulip")
d.life(4, 10, 4, "villager")
for x, colour in ((1, "orange"), (5, "white")):       # a curtain, rolled up
    d.set(x, 12, 6, f"{colour}_wool")
d.box(0, 12, 1, 0, 12, 5, slab("wood", True)), d.set(6, 12, 4, slab("wood", True)), d.set(6, 12, 5, slab("wood", True)), d.box(1, 12, 0, 2, 12, 0, slab("wood", True))
# long pennants under the floor
for x, z, colours in ((6, 3, "ryry"), (0, 3, "wbwbw"), (3, 0, "yyo")):
    for i, c in enumerate(colours):
        d.set(x, 8 - i, z, {"r": "red", "y": "yellow", "w": "white", "b": "blue", "o": "orange"}[c] + "_wool")
for x, z in ((0, 0), (6, 0), (0, 6), (6, 6)):
    d.set(x, 8, z, "lantern[hanging=true]")

# ---------------------------------------------------------------- down below: a fire, a bench, and something green

d.set(1, 1, 3, "campfire[facing=south,lit=true]"), d.set(2, 1, 1, stairs("wood", "north")), d.set(3, 1, 1, stairs("wood", "north"))
d.set(5, 1, 2, "rooted_dirt"), d.set(5, 2, 2, "azure_bluet"), d.set(5, 1, 3, "rooted_dirt"), d.set(5, 2, 3, "poppy")
d.set(5, 1, 4, "decorated_pot[facing=south]"), d.set(5, 1, 6, "note_block"), d.set(5, 2, 6, "potted_fern")

d.save()
