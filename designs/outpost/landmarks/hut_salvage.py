"""The salvager's: whatever came home from the city, sorted by kind and hung up for sale.

The shop is a tall shed under a roof of odd metal sheets, open to the boardwalk. Its railing is a collection of car doors, a traffic light
that still shines green says "open", and a crane lifts the latest find, a whole small car, out of the water.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("hut_salvage", "Salvager's shop", type="villager_hut", size=11, world="outpost")
S = d.size
E = S - 1


def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, kind="stone"):
    return f"{kind}_button[face=wall,facing={facing}]"


def hang(x, top, z, low, end):
    """Something on the end of a chain."""
    d.box(x, low + 1, z, x, top, z, "iron_chain[axis=y]"), d.set(x, low, z, end)


def brace(x, far, near, low=-5):
    """A sloping beam that carries the outer edge and leans on the bridge: one half block down for every block."""
    for z in range(far, near + 1):
        half = -4 - (z - far)
        if half < low * 2:
            break
        if half % 2 == 0:
            d.set(x, half // 2, z, "wood")
        else:
            d.set(x, half // 2, z, slab("wood", True)), d.set(x, half // 2 + 1, z, slab("wood"))


# ---------------------------------------------------------------- what holds it up

for x in (1, 5, 9):
    far = 1 if x < 9 else 3
    d.box(x, -1, far, x, -1, E, log("wood_beam", "z"))
    brace(x, far + 2, E - 1)
    d.box(x, -5, E, x, -2, E, "wood_log[axis=y]")
for z in (2, 6):
    d.box(0, -1, z, 6 if z < 3 else 10, -1, z, log("wood_beam", "x"))
hang(3, -1, 6, -4, "decorated_pot[facing=south]"), hang(7, -1, 6, -3, "lantern[hanging=true]"), hang(3, -1, 2, -2, "lantern[hanging=true]")
d.box(6, -2, 6, 6, -2, 6, "lime_concrete"), d.box(4, -2, 2, 4, -2, 2, "yellow_concrete")

# ---------------------------------------------------------------- the deck

for x in range(S):
    for z in range(1, S):
        if x > 6 and z < 3:
            continue
        inside = 1 <= x <= 5 and 2 <= z <= 5
        d.set(x, 0, z, "floor" if inside else "cobbles" if (x, z) in ((7, 6), (8, 6)) else "wood" if (z // 2 + x // 4) % 3 else "floor")

# ---------------------------------------------------------------- the shed: no two walls match

TOP = {0: 8, 1: 9, 2: 10, 3: 11, 4: 12, 5: 13, 6: 14, 7: 15}                 # of the roof, in halves


def under(z):
    return TOP[z] // 2 - 1


for z in range(1, 7):
    for y in range(1, under(z) + 1):
        d.set(0, y, z, "wall" if y < 5 else "wood")
        d.set(6, y, z, "accent" if y < 3 else ("light_gray_concrete", "cyan_terracotta")[z % 2] if z < 5 else "accent")
for x in range(1, 6):
    d.box(x, 1, 1, x, under(1), 1, "wood" if x % 2 else "wall")
    d.box(x, 1, 6, x, 4, 6, "wall"), d.box(x, 5, 6, x, under(6), 6, "wood")
for x in (0, 6):
    for z in (1, 6):
        d.box(x, 1, z, x, under(z), z, "wood_log[axis=y]")
SHEETS = ["roof", "waxed_weathered_cut_copper", "roof", "smooth_stone", "roof", "waxed_cut_copper", "roof"]
for x in range(7):
    for z, half in TOP.items():
        sheet = SHEETS[(x + (z > 3) * 3) % 7]
        d.set(x, half // 2, z, slab(sheet, half % 2 == 1))
        if half % 2 and 0 < z < 7 and x in (0, 6):
            d.set(x, half // 2 - 1, z, d.get(x, half // 2 - 2, z))

# road signs and shutters, where boards ran out
d.box(0, 4, 2, 0, 4, 3, "blue_concrete"), d.set(0, 1, 5, "green_concrete"), d.set(0, 1, 4, "green_concrete"), d.set(0, 5, 5, "yellow_concrete")
d.box(1, 1, 1, 2, 1, 1, "light_blue_concrete"), d.set(1, 2, 1, "light_blue_concrete"), d.set(4, 3, 1, "white_concrete"), d.set(5, 1, 1, "orange_terracotta")

# windows from different houses
d.set(0, 2, 3, "orange_stained_glass_pane"), d.set(0, 3, 3, "glass_pane"), d.set(0, 2, 4, "glass_pane"), d.set(0, 3, 4, "light_blue_stained_glass_pane")
d.box(2, 2, 1, 3, 2, 1, "glass_pane"), d.set(5, 2, 1, "lime_stained_glass_pane")
d.box(6, 3, 3, 6, 3, 4, "glass_pane")
d.box(1, 2, 6, 2, 3, 6, "glass_pane")
for x, glass in ((1, "yellow_stained_glass_pane"), (2, "glass_pane"), (3, "light_blue_stained_glass_pane"), (4, "glass_pane"), (5, "red_stained_glass_pane")):
    d.set(x, 6, 6, glass)
d.clear(4, 1, 6, 4, 2, 6)
d.door(4, 1, 6, "north", open=True)

# ---------------------------------------------------------------- inside: bed, stove, shelves, and a sky full of lamps

d.box(1, 1, 2, 2, 1, 5, "light_gray_carpet"), d.bed(1, 1, 3, "north", "orange")
d.box(3, 1, 2, 5, 1, 4, None)
d.set(2, 1, 2, "note_block"), d.set(2, 2, 2, "white_candle[candles=2,lit=true]")
d.set(3, 1, 2, "crafting_table"), d.set(3, 3, 2, "wood_shelf[facing=south]")
d.set(4, 1, 2, "furnace[facing=south,lit=true]"), d.set(4, 2, 2, "waxed_cut_copper"), d.set(4, 3, 2, "waxed_copper_block"), d.set(4, 4, 2, "waxed_copper_block")
d.set(4, 5, 2, "waxed_cut_copper"), d.set(4, 6, 2, "waxed_copper_block"), d.set(5, 6, 2, "waxed_copper_block"), d.set(5, 7, 2, "waxed_cut_copper"), d.set(5, 8, 2, "campfire[lit=true,facing=south]")
d.set(5, 1, 2, "decorated_pot[facing=south]"), d.loot(5, 1, 4, "warehouse", "west"), d.set(5, 1, 3, "note_block"), d.set(5, 2, 3, "note_block"), d.set(5, 1, 5, "note_block"), d.set(5, 2, 5, "potted_fern")
d.set(1, 1, 5, "wood"), d.set(1, 2, 5, "decorated_pot[facing=south]"), d.set(2, 1, 5, "redstone_lamp")
for x, z, low, lamp in ((1, 4, 4, "lantern[hanging=true]"), (2, 4, 4, "copper_lantern[hanging=true]"), (3, 5, 4, "soul_lantern[hanging=true]"), (3, 3, 3, "lantern[hanging=true]"), (5, 4, 4, "copper_lantern[hanging=true]")):
    d.box(x, low + 1, z, x, under(z), z, "iron_chain[axis=y]"), d.set(x, low, z, lamp)

# ---------------------------------------------------------------- the counter under its awning

for x in range(0, 7):
    cloth = "red_wool" if x % 2 else "white_wool"
    d.set(x, 5, 7, cloth), d.set(x, 4, 8, cloth), d.set(x, 4, 9, slab("wood", True) if x in (0, 6) else None)
d.set(3, 5, 7, "orange_wool"), d.set(4, 4, 8, "light_blue_wool")
for x in (0, 6):
    d.box(x, 1, 8, x, 3, 8, "wood_fence")
d.set(1, 1, 8, "smithing_table"), d.set(2, 1, 8, "wood"), d.set(3, 1, 8, "waxed_exposed_copper_grate")
d.set(2, 2, 8, "heavy_core"), d.set(1, 2, 8, "lantern[hanging=false]")
d.life(3, 1, 7, "villager", "toolsmith")
d.set(0, 1, 7, "wood"), d.set(0, 2, 7, "light_blue_stained_glass_pane")

# in front of it the sorted finds: pipes, tiles, lamps; panes on the railing
d.set(1, 1, 10, "wood"), d.set(1, 2, 10, "yellow_glazed_terracotta[facing=south]"), d.set(2, 1, 10, "blue_glazed_terracotta[facing=south]"), d.set(2, 2, 10, slab("waxed_cut_copper"))
d.set(0, 1, 9, "wood_fence"), d.set(0, 2, 9, "magenta_stained_glass_pane")

d.set(7, 1, 7, "waxed_copper_bulb[lit=true]"), d.set(7, 1, 8, "redstone_lamp"), d.set(7, 2, 7, "lightning_rod[facing=up]"), d.set(7, 2, 8, "copper_lantern[hanging=false]")

# ---------------------------------------------------------------- the traffic light

d.box(0, 1, 10, 0, 4, 10, "wood_fence")
for y, colour in ((6, "verdant_froglight[axis=x]"), (7, "yellow_concrete"), (8, "red_concrete"), (9, slab("polished_blackstone"))):
    d.set(0, y, 10, colour)
d.set(0, 5, 10, "wood_fence")

# ---------------------------------------------------------------- the yard: a railing of car doors

for z, colour in ((4, "yellow"), (5, "light_blue"), (6, "white"), (7, "red"), (8, "lime"), (9, "blue")):
    d.set(10, 1, z, f"{colour}_concrete"), d.set(10, 2, z, "gray_stained_glass_pane")
    d.set(9, 1, z, button("west") if z != 6 else None)
d.box(10, 1, 10, 10, 3, 10, "wood_fence"), d.set(10, 4, 10, "lantern[hanging=false]")
d.box(7, 1, 3, 10, 1, 3, "wood_fence"), d.box(10, 1, 3, 10, 3, 3, "wood_fence")
d.set(7, 1, 4, "iron_block"), d.set(7, 1, 5, "chipped_anvil[facing=north]"), d.set(7, 2, 4, "waxed_copper_grate"), d.loot(7, 1, 6, "tools", "east")

# ---------------------------------------------------------------- the crane and its catch

d.box(8, 1, 3, 8, 10, 3, log("wood_beam")), d.set(8, 11, 3, "wood_fence")
d.box(8, 9, 0, 8, 9, 6, log("wood_beam", "z")), d.set(8, 10, 2, stairs("wood", "south")), d.set(8, 10, 4, stairs("wood", "north"))
d.box(8, 7, 6, 8, 8, 6, "foundation")
for z in (0, 1):
    d.set(7, 2, z, "black_concrete"), d.set(10, 2, z, "black_concrete")
    d.box(7, 3, z, 10, 3, z, "red_concrete"), d.box(8, 4, z, 9, 4, z, "gray_stained_glass"), d.box(8, 5, z, 9, 5, z, slab("cut_red_sandstone"))
    d.set(10, 3, z, "ochre_froglight[axis=x]" if z else "red_concrete")
d.box(8, 5, 1, 8, 8, 1, "iron_chain[axis=y]")

d.save()
