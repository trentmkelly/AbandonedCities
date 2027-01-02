"""Where the road comes into the quiet valley. Nobody took anything past this barrier that hums, rings, ticks or sings: it stayed in the
lockers. From here on the footway is covered with felt.

The road runs through from south to north. People on foot go through the hall of lockers on the east; the keeper's hut is on the west.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, slab, stairs

d = Design("quiet_gate", "Quiet gate", size=17, world="site")
WHITE, BLUE, LAMP = "white_concrete", "blue_concrete", "redstone_lamp"
S = 16
d.box(0, 0, 0, S, 0, S, "grass")
d.box(5, 0, 0, 9, 0, S, "road")
d.box(4, 0, 0, 4, 0, S, "paving_2"), d.box(10, 0, 0, 10, 0, S, "paving_2")
for z in (1, 2, 5, 11, 14, 15):
    d.set(7, 0, z, WHITE)
d.box(5, 0, 10, 9, 0, 10, WHITE)

# ---- the keeper's hut: x 0-3 reaches out to the kerb with its window
d.box(0, 0, 4, 3, 0, 10, "paving_2"), d.box(1, 0, 5, 3, 0, 9, "floor")
d.walls(0, 1, 4, 4, 4, 10, "wall")
d.box(1, 1, 5, 3, 4, 9, None), d.clear(1, 1, 5, 3, 4, 9)
for x, z in ((0, 4), (4, 4), (0, 10), (4, 10)):
    d.box(x, 1, z, x, 4, z, "trim")
d.box(4, 2, 6, 4, 3, 8, "glass_pane"), d.box(4, 1, 6, 4, 1, 8, "accent"), d.set(5, 1, 7, None)
d.box(0, 3, 6, 0, 3, 8, "glass_pane"), d.box(1, 3, 4, 2, 3, 4, "glass_pane")
d.door(2, 1, 10, "north")
d.set(2, 4, 11, LAMP)
d.box(0, 5, 3, 5, 5, 11, slab("roof")), d.box(1, 5, 4, 4, 5, 10, "roof"), d.box(2, 6, 5, 3, 6, 9, slab("roof"))
d.box(1, 5, 5, 3, 5, 9, slab("roof", True))
d.set(3, 1, 6, "birch_planks"), d.set(3, 1, 7, "birch_planks"), d.set(3, 1, 8, "birch_planks")
d.set(2, 1, 7, stairs("birch", "west")), d.set(3, 2, 6, "flower_pot"), d.set(3, 2, 8, "white_carpet")
d.set(1, 1, 5, "furnace[facing=south]"), d.set(1, 2, 5, "flower_pot"), d.box(1, 3, 5, 1, 6, 5, None)
d.set(1, 6, 5, "trim_wall"), d.set(1, 7, 5, "trim_wall"), d.set(1, 5, 5, "roof")
d.loot(1, 1, 8, "home", "east"), d.set(1, 1, 7, "barrel[facing=up]"), d.set(2, 4, 7, LAMP)
# His slippers, side by side at the door
d.set(1, 1, 9, "blue_carpet")

# ---- the barrier, down, with a stone counterweight; whoever walks goes round by the lockers
d.box(5, 1, 9, 5, 2, 9, WHITE), d.set(5, 3, 9, slab("trim"))
d.set(5, 1, 10, None), d.blocks.pop((5, 1, 10), None)
for x in range(6, 10):
    d.set(x, 2, 9, BLUE if x % 2 else WHITE)
d.set(10, 1, 9, "trim_wall"), d.set(10, 2, 9, "trim_wall")
d.set(4, 2, 9, "wall")

# ---- the hall of lockers: one way in, one way out
X1, X2, Z1, Z2 = 11, 16, 3, 13
d.box(X1, 0, Z1, X2, 0, Z2, "paving")
d.box(12, 0, Z1, 15, 0, Z2, "smooth_stone")
d.box(X1, 1, Z1, X1, 4, Z2, "wall"), d.box(X2, 1, Z1, X2, 4, Z2, "wall")
for z in (Z1, 8, Z2):
    d.box(X1, 1, z, X1, 4, z, "trim"), d.box(X2, 1, z, X2, 4, z, "trim")
for z in (5, 6, 10, 11):
    d.set(X1, 3, z, "glass_pane"), d.set(X2, 3, z, "glass_pane")
for z in (Z1, Z2):                                             # open ends with a frame
    d.set(12, 1, z, "accent"), d.set(12, 2, z, "accent"), d.set(12, 3, z, "accent")
    d.set(15, 1, z, "accent"), d.set(15, 2, z, "accent"), d.set(15, 3, z, "accent")
    d.box(12, 4, z, 15, 4, z, "trim")
d.box(10, 5, 2, 16, 5, 14, slab("roof")), d.box(11, 5, 3, 16, 5, 13, "roof"), d.box(12, 6, 4, 15, 6, 12, slab("roof"))
d.box(12, 5, 4, 15, 5, 12, slab("roof", True))
# What they gave up. Most doors are shut; some stand open
left = {4: ("note_block", None), 5: (None, "bell[attachment=floor,facing=west]"), 6: (None, None), 7: ("jukebox", None), 9: (None, "note_block"),
        10: (None, None), 11: ("bell[attachment=floor,facing=west]", None), 12: (None, None)}
for z in range(4, 13):
    if z == 8:
        d.box(15, 1, z, 15, 3, z, WHITE)
        continue
    for y, thing in zip((1, 2), left[z]):
        if thing:
            d.set(15, y, z, thing), d.set(14, y, z, "iron_trapdoor[facing=south,half=bottom,open=true]" if z < 8 else "iron_trapdoor[facing=north,half=bottom,open=true]")
        else:
            d.set(15, y, z, WHITE if z % 2 else "light_blue_concrete")
    d.set(15, 3, z, WHITE)
for z in (6, 10, 12):
    d.set(14, 2, z, "birch_button[face=wall,facing=west]")
d.loot(15, 1, 6, "shop", "west")
d.set(15, 1, 10, "barrel[facing=west]"), d.set(15, 2, 12, "barrel[facing=west]")
d.box(12, 1, 5, 12, 1, 7, slab("birch")), d.box(12, 1, 9, 12, 1, 11, slab("birch"))
d.set(12, 1, 8, "birch_planks"), d.set(12, 2, 8, "flower_pot")
for z in (6, 10):
    d.set(13, 4, z, None)
    d.set(13, 5, z, LAMP)
# The felt begins where the lockers end
for z in range(0, 8):
    for x in (13, 14) if z >= 3 else ((12, 13) if z == 2 else ()):
        if d.get(x, 1, z) is None:
            d.set(x, 1, z, "light_gray_carpet")
d.box(10, 1, 0, 11, 1, 1, "light_gray_carpet"), d.box(12, 0, 1, 14, 0, 2, "paving"), d.box(11, 0, 0, 12, 0, 1, "paving")
d.box(12, 1, 1, 13, 1, 1, "light_gray_carpet")
d.box(10, 0, 14, 14, 0, 15, "paving"), d.box(13, 0, 14, 14, 0, 14, "paving")

# ---- the sign of the array on a board, high enough to see from a cart
d.box(1, 1, 14, 1, 3, 14, "trim_wall"), d.box(3, 1, 14, 3, 3, 14, "trim_wall")
d.box(0, 4, 14, 4, 7, 14, WHITE)
for x, y in ((0, 7), (0, 6), (1, 5), (2, 5), (3, 5), (4, 6), (4, 7)):
    d.set(x, y, 14, BLUE)
d.box(0, 8, 14, 4, 8, 14, slab("trim"))
# Fence on either side, so that nobody misses the gate
for x in (0, 1, 2, 3):
    d.set(x, 1, 2, "wood_fence")
d.tree(1, 1, 0, 4, 1.8, leaves="birch_leaves", trunk="birch_log[axis=y]")
d.box(15, 1, 15, 15, 1, 15, "wood_leaves[persistent=true]"), d.box(16, 1, 14, 16, 1, 16, "wood_leaves[persistent=true]")
for x, z in ((1, 12), (3, 13), (0, 16), (3, 16), (14, 16), (15, 0), (16, 1), (2, 3)):
    if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass":
        d.set(x, 1, z, "short_grass")
d.mark(7, 1, 0, "road", "north")
d.mark(10, 1, 0, "path", "north")
d.save()
