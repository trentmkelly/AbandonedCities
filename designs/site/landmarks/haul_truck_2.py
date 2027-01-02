"""The same dump truck in the middle of a repair: three wheels off, on timber and jacks, its body raised on two rams. The last load
lies behind it and is the way up into the body; at its upper end something has nested."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab
from haul_truck_kit import *

d = Design("haul_truck_2", "Haul truck on blocks", type="haul_truck", size=17, world="site")
CX = 10

pit_floor(d)
chassis(d, CX)
# ---- One wheel still on, the hubs of the others bare
tyre(d, CX + 5, 1, 10, 2, 1)
for x, z in ((CX - 4, 12), (CX - 5, 4), (CX + 5, 4)):
    d.box(x, 2, z - 1, x, 4, z + 1, GREY), d.set(x, 3, z, ORANGE)
    d.set(x, 2, z - 1, None), d.clear(x, 2, z - 1, x, 2, z - 1), d.clear(x, 2, z + 1, x, 2, z + 1)
    d.clear(x, 4, z - 1, x, 4, z - 1), d.clear(x, 4, z + 1, x, 4, z + 1)
for x, z in ((CX - 3, 4), (CX + 3, 4), (CX - 3, 12), (CX + 2, 12)):             # timber under the axles
    for y in (1, 2):
        for a in (-1, 0, 1):
            d.set(x, y, z + a, f"spruce_log[axis={'x' if y == 1 else 'z'}]")
for x in (CX - 1, CX + 1):                                                      # two jacks under the frame
    d.set(x, 1, 8, ORANGE), d.set(x, 2, 8, "polished_blackstone_wall"), d.set(x, 3, 8, DARK), d.set(x, 4, 8, DARK)
tyre(d, 0, 1, 8, 2, 0, flat=True), tyre(d, 0, 3, 8, 1, 0, flat=True)
d.set(2, 2, 10, GREY)                                                            # nobody gets stuck in the hub
tyre(d, 0, 1, 2, 2, 1)

# ---- The body, tilted: half a layer up for each step to the front
for z in range(1, 10):
    surface = 11 + z
    y = (surface - 1) // 2
    for x in range(CX - 5, CX + 6):
        if surface % 2:
            d.set(x, y, z, slab(STEP)), d.set(x, y - 1, z, paint if abs(x - CX) in (2, 5) else None)
        else:
            d.set(x, y, z, "smooth_stone")
    for side in (-1, 1):
        d.box(CX + 5 * side, y, z, CX + 5 * side, y + 2, z, paint)
        d.set(CX + 6 * side, y + 3, z, paint), d.set(CX + 5 * side, y + 3, z, paint)
        if z % 3 == 1:
            d.box(CX + 6 * side, y, z, CX + 6 * side, y + 2, z, WORN if z == 4 else ORANGE)
d.box(CX - 5, 9, 10, CX + 5, 13, 10, paint)
d.box(CX - 6, 13, 10, CX + 6, 13, 12, paint)
for x in range(CX - 6, CX + 7):
    d.set(x, 13, 12, ORANGE if x // 2 % 2 else BLACK)
for side in (-1, 1):                                                            # the rams
    d.box(CX + side, 5, 7, CX + side, 6, 7, ORANGE)
    d.box(CX + side, 7, 7, CX + side, 8, 7, "quartz_pillar[axis=y]")
d.box(CX + 2, 11, 10, CX + 5, 11, 13, PALE)                                     # the cab has a roof of its own
d.box(CX + 1, 11, 14, CX + 5, 11, 14, slab("polished_blackstone", top=True))
# from the deck to the frame under the body
d.set(CX, 5, 9, stairs(STEP, "south")), d.set(CX, 6, 9, None), d.clear(CX, 6, 9, CX, 8, 9)
d.set(CX, 6, 10, STEP), d.clear(CX, DECK, 10, CX, DECK, 10)
d.set(CX, 6, 10, stairs(STEP, "south"))
d.box(CX - 1, 4, 6, CX + 1, 4, 9, GRATE)
d.clear(CX, 9, 10, CX, 9, 10)

# ---- The last load, and what came to live up there
for x in range(CX - 6, CX + 7):
    for z in range(0, 4):
        n = min(5, 7 - abs(x - CX)) - z
        for y in range(1, n + 1):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "coarse_dirt" if (x + y + z) % 3 else "tuff")
d.box(CX - 4, 10, 9, CX - 2, 10, 9, "hay_block"), d.set(CX - 4, 10, 8, "hay_block"), d.set(CX - 4, 11, 9, "hay_block")
d.set(CX - 3, 11, 9, "turtle_egg[eggs=3]"), d.set(CX - 2, 10, 8, "moss_carpet"), d.set(CX - 2, 9, 8, "smooth_stone")
d.loot(CX + 4, 10, 9, "treasure", "north")
# ---- The mechanic's corner
d.loot(3, 1, 6, "tools", "south"), d.set(2, 1, 5, "anvil[facing=west]"), d.set(3, 1, 5, "crafting_table")
d.set(1, 1, 14, "barrel[facing=up]"), d.set(2, 1, 14, stairs("acacia", "west"))
d.box(0, 1, 14, 0, 4, 14, "polished_blackstone_wall"), d.set(0, 5, 14, LAMP), d.set(0, 5, 13, LAMP)
d.save()
