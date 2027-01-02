"""Gatehouse, weighbridge, offices and changing house of the mine: one building that stands across the road.

  West     washing hall | changing hall, where the clothes hang on chains from the ceiling | lamp room
  Middle   the road; the weighbridge under the arch; over it the drawing office with the model of the pit; on its roof the look-out
  East     wages hall | weigh office, stairs in the tower, offices | first aid

Everything hangs together above the road and below it: the gallery in the changing hall leads over the bridge to the offices, and the pit
under the weighbridge leads back.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, log, opposite, slab, stairs
from mine_kit import BARS, BLACK, CHAIN, DARK, GLASS, GREY, LAMP, ORANGE, PALE, POST, STEEL, WHITE, diamond, face, hazard, locker, mast, pier, vehicle, window

d = Design("mine_office", "Mine office", size=41, world="site")

F1, F2, TOP = 6, 11, 17
TILE = lambda x, y, z: WHITE if (x + z) % 2 else PALE


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 40, 0, 40, "grass")
d.box(13, 0, 0, 27, 0, 40, "paving")
d.box(15, 0, 0, 25, 0, 40, "road")
for z in list(range(1, 10, 3)) + list(range(32, 41, 3)):
    d.box(20, 0, z, 20, 0, z + 1, WHITE)
d.box(1, 0, 39, 12, 0, 40, "paving"), d.box(28, 0, 39, 39, 0, 40, "paving")
d.box(1, 0, 0, 12, 0, 1, "cobbles"), d.box(28, 0, 0, 39, 0, 0, "cobbles")


# ------------------------------------------------------------------------------------------------ Shells

def block(x1, z1, x2, z2, top, base=1):
    d.walls(x1, base, z1, x2, top, z2, lambda x, y, z: "foundation" if y <= 2 else "wall")


def flat(x1, z1, x2, z2, y, skip=lambda x, z: False):
    """A flat roof with a cornice and a low parapet."""
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: "trim" if x in (x1, x2) or z in (z1, z2) else "flat_roof")
    d.walls(x1, y + 1, z1, x2, y + 1, z2, lambda x, _, z: None if skip(x, z) else "trim" if (x - x1) % 4 == 0 and (z - z1) % 4 == 0 else "trim_wall")


block(1, 29, 13, 38, 6)                                      # washing hall
block(1, 2, 13, 11, 6)                                       # lamp room
block(1, 11, 13, 29, 15)                                     # changing hall
block(27, 29, 39, 38, 5)                                     # wages hall
block(27, 1, 39, 11, 5)                                      # first aid
block(27, 11, 39, 29, 16)                                    # offices
d.box(2, 0, 30, 12, 0, 37, TILE), d.box(2, 0, 12, 12, 0, 28, lambda x, y, z: "smooth_stone" if (x + z) % 2 else "polished_andesite")
d.box(2, 0, 3, 12, 0, 10, "polished_andesite")
d.box(28, 0, 30, 38, 0, 37, lambda x, y, z: "dark_oak_planks" if (x + z) % 2 else "birch_planks")
d.box(28, 0, 12, 38, 0, 28, "smooth_stone"), d.box(28, 0, 2, 38, 0, 10, TILE)
d.box(28, F1, 12, 38, F1, 28, "floor"), d.box(28, F2, 12, 38, F2, 28, "floor")

# The bridge: the drawing office over the road
d.box(13, F2, 12, 27, F2, 28, "floor")
d.box(14, F2, 12, 26, F2, 12, "trim"), d.box(14, F2, 28, 26, F2, 28, "trim")
d.walls(13, 12, 12, 27, 16, 28, "wall")
for z in (11, 29):
    d.box(14, F2, z, 26, F2, z, hazard)
    d.box(14, 12, z, 26, 12, z, slab("trim"))
    d.box(14, 16, z, 26, 16, z, stairs("trim", "south" if z == 11 else "north", top=True))
for z in range(13, 28, 2):
    d.box(14, F2 - 0, z, 26, F2 - 0, z, log("wood_beam", "x"))
for z in (12, 16, 20, 24, 28):                               # corbels; the road stays clear
    for x, side in ((14, "west"), (26, "east")):
        d.set(x, 10, z, stairs("trim", side, top=True))
for z in (11, 29):
    for x in (14, 26):
        d.box(x, 1, z, x, 9, z, lambda x, y, z: hazard(x, y, z) if y <= 3 else "accent"), d.set(x, 10, z, "trim")
for x in (17, 20, 23):
    for z in (15, 20, 25):
        d.set(x, F2, z, LAMP)
for side, plane in (("north", 12), ("south", 28)):
    for a in (15, 19, 23):
        window(d, side, plane, a - (a == 23) * 1, a + 2 + (a == 15) * 0, 13, 15)
    for a in (18, 22):
        pier(d, side, plane, a, 13, 15, cap=False) if side == "south" else d.box(a, 13, plane, a, 15, plane, "accent")
d.box(18, 13, 12, 18, 15, 12, "accent")

# Roofs
flat(13, 12, 39, 28, TOP, skip=lambda x, z: (x == 13 and z > 11) or (z == 12 and 15 <= x <= 25) or x >= 34 and z <= 22)
d.box(27, TOP, 11, 39, TOP, 11, "trim"), d.box(27, TOP, 29, 39, TOP, 29, "trim"), d.box(27, TOP + 1, 29, 39, TOP + 1, 29, "trim_wall"), d.box(28, TOP + 1, 28, 38, TOP + 1, 28, None)
d.box(27, TOP + 1, 11, 33, TOP + 1, 11, "trim_wall")
for x in range(28, 39):
    if d.get(x, TOP + 1, 28):
        d.clear(x, TOP + 1, 28, x, TOP + 1, 28)
for x in range(28, 34):
    d.clear(x, TOP + 1, 12, x, TOP + 1, 12)
d.box(27, TOP, 12, 27, TOP, 28, "flat_roof"), d.box(14, TOP, 12, 26, TOP, 12, "trim")
flat(1, 29, 13, 38, 7, skip=lambda x, z: z == 29), flat(1, 2, 13, 11, 7, skip=lambda x, z: z == 11)
flat(27, 29, 39, 38, F1, skip=lambda x, z: z == 29), flat(27, 1, 39, 11, F1, skip=lambda x, z: z == 11)
for y in (7, 8):
    for z in (11, 29):
        d.box(1, y, z, 13, y, z, "wall")
for z in (11, 29):
    d.box(27, F1, z, 39, F1 + 1, z, "wall")
# A low pitched roof over the changing hall, with a louvred ridge
for x in range(0, 15):
    i = min(x, 14 - x)
    h = 16 + i // 2
    for z in range(10, 31):
        if z in (11, 29):
            for y in range(16, h):
                d.set(x, y, z, "wall") if 1 <= x <= 13 else None
        d.set(x, h, z, "roof" if i % 2 else slab("roof"))
for z in range(10, 31):
    if z < 12 or z > 28:
        d.set(14, 16, z, slab("roof"))
    else:
        d.set(14, 16, z, "wall"), d.set(13, 16, z, "wall")
d.clear(6, 19, 13, 8, 19, 27), d.clear(6, 18, 13, 8, 18, 27)
d.box(5, 19, 13, 9, 19, 27, lambda x, y, z: None if 6 <= x <= 8 and 13 < z < 27 else "accent")
d.box(5, 20, 13, 9, 20, 27, lambda x, y, z: None if 6 <= x <= 8 and 13 < z < 27 else "accent" if z in (13, 27) or z % 4 == 0 else f"iron_trapdoor[facing={'west' if x == 5 else 'east'},half=bottom,open=true]" if x in (5, 9) else "accent")
d.box(4, 21, 12, 10, 21, 28, slab("roof")), d.box(6, 21, 12, 8, 21, 28, "roof"), d.box(7, 22, 12, 7, 22, 28, slab("roof"))


# ------------------------------------------------------------------------------------------------ Façades

for z in (11, 15, 20, 25, 29):
    pier(d, "west", 1, z, 1, 13)
for a, b in ((12, 14), (16, 19), (21, 24), (26, 28)):
    window(d, "west", 1, a, b, 6, 13, bars=None)
    d.box(1, 9, a, 1, 9, b, "trim")
    window(d, "west", 1, a, b, 2, 3) if a != 12 else None
for a, b in ((3, 5), (9, 11)):
    window(d, "south", 29, a, b, 10, 14), window(d, "north", 11, a, b, 10, 14)
window(d, "south", 29, 6, 8, 10, 16), window(d, "north", 11, 6, 8, 10, 16)
for side, plane in (("south", 29), ("north", 11)):
    for a in (2, 12):
        pier(d, side, plane, a, 9, 14)
# Washing hall
for a, b in ((2, 4), (10, 12)):
    window(d, "south", 38, a, b, 4, 5)
for a, b in ((31, 32), (35, 36)):
    window(d, "west", 1, a, b, 4, 5)
for x in (1, 13):
    pier(d, "south", 38, x, 1, 5)
d.clear(6, 1, 38, 8, 3, 38), d.box(5, 4, 39, 9, 4, 39, slab("trim")), d.set(7, 4, 39, LAMP), d.set(7, 5, 39, slab("trim"))
d.clear(13, 1, 36, 13, 3, 36), d.set(14, 4, 36, LAMP)
# Lamp room
window(d, "west", 1, 4, 5, 3, 4), window(d, "west", 1, 7, 8, 3, 4)
d.clear(13, 1, 6, 13, 3, 7), d.set(14, 4, 6, LAMP), d.set(14, 4, 7, LAMP)
for z in (2, 9):
    pier(d, "east", 13, z, 1, 5)
for x in (1, 7, 13):
    pier(d, "north", 2, x, 1, 5)
# Wages hall
for a, b in ((28, 29), (33, 34), (36, 37)):
    window(d, "south", 38, a, b, 2, 4)
d.clear(31, 1, 38, 31, 2, 38), d.door(31, 1, 38, "north", open=True)
d.box(30, 3, 39, 32, 3, 39, slab("trim")), d.set(31, 3, 39, LAMP), d.set(31, 4, 39, slab("trim"))
for a, b in ((31, 32), (35, 36)):
    window(d, "west", 27, a, b, 2, 4), window(d, "east", 39, a, b, 2, 4)
for z in (30, 34, 38):
    pier(d, "east", 39, z, 1, 4)
for x in (27, 35, 39):
    pier(d, "south", 38, x, 1, 4)
# First aid: a white cross on green, never on red
d.clear(27, 1, 5, 27, 3, 6), d.door(27, 1, 5, "east", open=True), d.door(27, 1, 6, "east", hinge="right", open=True), d.box(27, 3, 5, 27, 3, 6, GLASS)
d.box(27, 2, 8, 27, 4, 10, lambda x, y, z: WHITE if y == 3 or z == 9 else "green_concrete")
d.box(26, 4, 4, 26, 4, 7, slab("trim")), d.set(26, 4, 5, LAMP)
for a, b in ((29, 31), (34, 37)):
    window(d, "north", 1, a, b, 3, 4)
for a, b in ((3, 4), (7, 8)):
    window(d, "east", 39, a, b, 3, 4)
for z in (1, 6):
    pier(d, "east", 39, z, 1, 4)
# Offices
for z in (11, 17, 23, 29):
    pier(d, "east", 39, z, 1, 15)
for y1, y2 in ((8, 9), (13, 15)):
    window(d, "east", 39, 25, 27, y1, y2)
    for a, b in ((29, 31), (34, 36)):
        window(d, "south", 29, a, b, y1, y2)
    window(d, "north", 11, 29, 32, y1, y2)
window(d, "east", 39, 25, 27, 2, 4)
for z1, z2 in ((13, 15), (19, 21)):
    for y1, y2 in ((3, 5), (8, 10), (13, 16)):
        window(d, "east", 39, z1, z2, y1, y2)
d.clear(27, 1, 25, 27, 2, 25), d.door(27, 1, 25, "east", open=True), d.set(26, 3, 25, LAMP), d.set(27, 3, 25, "trim")
# Windows of the offices under the arch
for a, b in ((15, 18), (23, 26)):
    window(d, "west", 27, a, b, 8, 9, sill=False)
# The bay of the weigher
d.clear(27, 1, 14, 27, 4, 19)
d.box(26, 0, 14, 26, 4, 19, lambda x, y, z: "foundation" if y <= 1 else "trim" if y == 4 or z in (14, 19) else GLASS)
d.box(26, 5, 14, 26, 5, 19, slab("trim")), d.box(27, 5, 14, 27, 5, 19, "wall")


# ------------------------------------------------------------------------------------------------ The tower and its stairs

d.box(34, 1, 12, 34, 16, 22, WHITE), d.box(34, 1, 22, 38, 16, 22, WHITE)
d.box(35, TOP, 12, 38, TOP, 21, "floor")
d.walls(34, TOP + 1, 11, 39, 21, 22, "wall")
for x in (34, 39):
    for z in (11, 22):
        d.box(x, TOP + 1, z, x, 21, z, "accent")
window(d, "west", 34, 16, 20, TOP + 2, 20), window(d, "east", 39, 14, 19, TOP + 2, 20), window(d, "north", 11, 36, 37, TOP + 2, 20), window(d, "south", 22, 36, 37, TOP + 2, 20)
d.box(33, 22, 10, 40, 22, 23, slab("trim", top=True)), d.box(34, 22, 11, 39, 22, 22, "trim")
d.walls(34, 23, 11, 39, 23, 22, "trim_wall")
for x in (34, 39):
    for z in (11, 16, 17, 22):
        d.box(x, 23, z, x, 24, z, "accent")
d.hip_roof(33, 10, 40, 23, 25, height=2)
d.box(35, 26, 12, 38, 26, 21, slab("roof"))
d.box(34, 25, 11, 39, 25, 22, lambda x, y, z: d.get(x, y, z) or None)
d.set(36, 24, 16, LAMP), d.set(37, 24, 17, LAMP), d.set(36, 25, 16, "wood"), d.set(37, 25, 17, "wood")
d.flight(37, 1, 19, "north", 6, width=2, material="polished_andesite", under="smooth_stone")
d.flight(36, 7, 14, "south", 5, width=2, material="polished_andesite", under="smooth_stone")
d.flight(37, 12, 19, "north", 6, width=2, material="polished_andesite", under="smooth_stone")
for z in range(15, 20):
    d.set(36, TOP + 1, z, BARS)
d.set(36, TOP + 1, 14, BARS)
d.box(36, TOP + 1, 20, 38, TOP + 1, 20, BARS)
d.box(36, F2 + 1, 15, 36, F2 + 1, 18, BARS), d.set(35, F2 + 1, 14, BARS), d.set(36, F2 + 1, 14, BARS)
d.box(36, F1 + 1, 19, 36, F1 + 1, 20, BARS)
d.box(37, F1 + 1, 20, 38, F1 + 1, 20, BARS)
for y in range(TOP + 1, 23):
    d.set(35, y, 21, "ladder[facing=north]")
for y in (F1 - 1, F2 - 1, 16):
    d.set(35, y, 12, LAMP)
d.set(35, 21, 14, LAMP)
d.clear(34, TOP + 1, 12, 34, TOP + 2, 13), d.door(34, TOP + 1, 13, "east", open=True), d.door(34, TOP + 1, 12, "east", hinge="right", open=True)
# The siren and the chair of whoever watched from up here
d.set(38, 23, 12, "barrel[facing=up]"), d.set(38, 24, 12, "flower_pot"), d.set(36, 23, 13, stairs("spruce", "south"))
d.set(38, 23, 21, "note_block")


# ------------------------------------------------------------------------------------------------ The look-out

d.box(15, TOP, 7, 25, TOP, 11, "smooth_stone")
d.walls(15, TOP, 7, 25, TOP, 12, lambda x, y, z: "trim" if z < 12 else None)
for z in range(8, 12):
    for x, side in ((15, "west"), (25, "east")):
        if z > 9:
            d.set(x, TOP - 1, z, stairs("trim", side, top=True))
for x in (16, 20, 24):
    d.set(x, TOP - 1, 11, "trim"), d.set(x, TOP - 1, 10, stairs("trim", "south", top=True)), d.set(x, TOP - 2, 11, stairs("trim", "south", top=True))
d.box(15, TOP + 1, 7, 15, TOP + 1, 11, BARS), d.box(25, TOP + 1, 7, 25, TOP + 1, 11, BARS), d.box(15, TOP + 1, 7, 25, TOP + 1, 7, BARS)
for x in (15, 20, 25):
    d.set(x, TOP + 1, 7, "trim"), d.set(x, TOP + 2, 7, LAMP)
for x in (17, 23):                                           # telescopes
    d.set(x, TOP + 1, 8, "polished_deepslate_wall"), d.set(x, TOP + 2, 8, "lightning_rod[facing=north]")
d.box(18, TOP + 1, 10, 22, TOP + 1, 10, stairs("wood", "south"))
# A table with what they drank to
d.box(19, TOP + 1, 15, 21, TOP + 1, 15, slab("wood", top=True)), d.set(19, TOP + 2, 15, "flower_pot"), d.set(21, TOP + 2, 15, "flower_pot")
for x1, x2, z in ((15, 17, 20), (23, 25, 20), (29, 31, 20)):   # roof lights
    d.box(x1, TOP, z, x2, TOP, z + 3, "glass"), d.walls(x1 - 1, TOP + 1, z - 1, x2 + 1, TOP + 1, z + 4, slab("trim")), d.box(x1, TOP + 1, z, x2, TOP + 1, z + 3, "glass")
# The sign of the mine stands on the south edge
for x in range(15, 26):
    for dy in range(0, 9):
        far = abs(x - 20) + abs(dy - 4)
        if 3 <= far <= 4:
            d.set(x, TOP + 1 + dy, 28, ORANGE), d.set(x, TOP + 1 + dy, 27, ORANGE)
        elif far == 2:
            d.set(x, TOP + 1 + dy, 28, BLACK), d.set(x, TOP + 1 + dy, 27, BLACK)
for x in (18, 22):
    d.box(x, TOP + 1, 26, x, TOP + 3, 26, "polished_deepslate_wall"), d.set(x, TOP + 4, 26, STEEL)
for x in (16, 24):
    d.set(x, TOP + 1, 27, LAMP)
for x in (28, 31):
    d.box(x, TOP + 1, 25, x + 1, TOP + 2, 26, "accent"), d.box(x, TOP + 3, 25, x + 1, TOP + 3, 26, slab("trim"))


# ------------------------------------------------------------------------------------------------ The weighbridge, and the room under it

d.box(14, -5, 13, 26, -1, 27, GREY)
d.box(15, 0, 13, 25, 0, 27, lambda x, y, z: ORANGE if x in (15, 25) or z in (13, 27) else STEEL if (x - 16) % 3 == 0 or z == 20 else "smooth_stone")
d.dig(16, -3, 14, 24, -1, 26)
d.box(16, -4, 14, 24, -4, 26, "polished_andesite")
for z in (15, 18, 22, 25):                                   # levers that carried everything
    d.box(16, -1, z, 24, -1, z, STEEL)
for x in (18, 22):
    for z in (15, 25):
        d.set(x, -3, z, "anvil[facing=east]"), d.set(x, -2, z, "polished_deepslate_wall")
    d.box(x, -1, 15, x, -1, 25, ORANGE)
d.clear(17, -3, 20, 23, -2, 21), d.dig(17, -3, 20, 23, -2, 21)
d.box(19, -3, 23, 21, -3, 24, GREY), d.set(20, -2, 23, "grindstone[face=floor,facing=east]"), d.set(19, -2, 24, "lever[face=floor,facing=east]")
for x, z in ((20, 14), (20, 26), (16, 24), (24, 16)):
    d.set(x, -1, z, LAMP)
d.set(24, -3, 26, "barrel[facing=up]"), d.loot(16, -3, 14, "tools", "south"), d.set(23, -3, 26, stairs("spruce", "south")), d.set(24, -2, 26, "flower_pot")
# East: down from the weigh office
d.box(25, -5, 20, 32, -1, 22, GREY)
d.dig(25, -3, 21, 27, -1, 21), d.box(25, -4, 21, 27, -4, 21, "polished_andesite")
d.dig(28, -3, 21, 31, 0, 21)
for i in range(4):
    d.set(28 + i, -3 + i, 21, stairs("polished_andesite", "east")), d.box(28 + i, -4, 21, 28 + i, -4 + i, 21, "polished_andesite")
# West: up into the changing hall
d.box(8, -5, 19, 15, -1, 21, GREY)
d.dig(13, -3, 20, 15, -1, 20), d.box(13, -4, 20, 15, -4, 20, "polished_andesite")
d.dig(9, -3, 20, 12, 0, 20)
for i in range(4):
    d.set(12 - i, -3 + i, 20, stairs("polished_andesite", "west")), d.box(12 - i, -4, 20, 12 - i, -4 + i, 20, "polished_andesite")
# Bars across the road, both up; lamps that said stop
for x, z in ((14, 32), (26, 8)):
    d.box(x, 1, z, x, 2, z, STEEL), d.box(x, 3, z, x, 9, z, lambda x, y, z: ORANGE if y // 2 % 2 else BLACK)
for x, z in ((26, 32), (14, 8)):
    d.box(x, 1, z, x, 3, z, "polished_deepslate_wall"), d.set(x, 4, z, LAMP), d.set(x, 5, z, LAMP), d.set(x, 6, z, slab("polished_blackstone"))


# ------------------------------------------------------------------------------------------------ Washing hall

d.clear(6, 1, 29, 8, 3, 29)
d.box(2, 1, 30, 12, 1, 30, lambda x, y, z: None if 5 <= x <= 9 else "water_cauldron[level=3]" if x % 2 == 0 else "quartz_block")
d.box(2, 2, 30, 12, 2, 30, lambda x, y, z: None if 5 <= x <= 9 else "tripwire_hook[facing=south]" if x % 2 == 0 else None)
d.box(2, 3, 30, 4, 4, 30, GLASS), d.box(10, 3, 30, 12, 4, 30, GLASS)
# The trough that everybody walked through in their boots
d.box(2, -2, 32, 12, -1, 35, "stone_bricks")
d.box(2, 0, 33, 12, 0, 34, "water"), d.box(2, -1, 33, 12, -1, 34, "dark_prismarine")
d.box(2, 0, 32, 12, 0, 32, "smooth_stone"), d.box(2, 0, 35, 12, 0, 35, "smooth_stone")
for x in (4, 10):
    d.box(x, 1, 33, x, 1, 34, BARS)
for x in (2, 3, 11, 12):
    d.set(x, 1, 32, "grindstone[face=floor,facing=north]")
# Showers in the south-west, benches in the south-east
for x in (2, 4):
    d.box(x, 1, 36, x, 1, 37, None)
d.box(3, 1, 37, 3, 3, 37, "quartz_block"), d.box(5, 1, 37, 5, 3, 37, "quartz_block"), d.box(5, 1, 36, 5, 3, 36, GLASS)
for x in (2, 4):
    d.set(x, 4, 37, "hopper"), d.set(x, 5, 37, CHAIN), d.set(x, 6, 37, CHAIN)
d.box(10, 1, 37, 12, 1, 37, slab("spruce", top=True)), d.set(10, 2, 37, "white_carpet"), d.set(12, 2, 37, "flower_pot")
for x in (4, 10):
    d.set(x, 6, 33, LAMP), d.set(x, 6, 31, LAMP)
d.box(2, 3, 31, 2, 3, 36, lambda x, y, z: None)
# A tank on the roof
d.cylinder(4, 9, 33, 2.3, 12, "wood"), d.cylinder(4, 13, 33, 2.3, 13, slab("roof")), d.box(3, 8, 32, 5, 8, 34, STEEL), d.cylinder(4, 11, 33, 2.3, 11, GREY)
d.box(8, 7, 32, 10, 7, 35, "glass"), d.walls(7, 8, 31, 11, 8, 36, slab("trim")), d.box(8, 8, 32, 10, 8, 35, "glass")


# ------------------------------------------------------------------------------------------------ Changing hall

# Gallery along the north and the east, stairs along the west wall
d.box(2, F2, 12, 12, F2, 13, "smooth_stone"), d.box(11, F2, 12, 12, F2, 28, "smooth_stone")
d.flight(2, 1, 24, "north", F2, material="wood", under="wood")
d.box(3, F2, 14, 10, F2, 14, STEEL), d.box(3, F2 + 1, 14, 10, F2 + 1, 14, BARS)
d.box(10, F2, 14, 10, F2, 28, STEEL), d.box(10, F2 + 1, 14, 10, F2 + 1, 28, BARS)
d.set(3, F2 + 1, 13, None)
for i in range(11):
    if i > 1:
        d.set(3, 1 + i, 24 - i, "wood_fence") if i < 10 else None
for z in (16, 20, 24, 28):
    d.set(11, F2 - 1, z, stairs("polished_deepslate", "east", top=True)), d.set(12, F2 - 1, z, STEEL)
d.clear(13, F2 + 1, 19, 13, F2 + 3, 21), d.box(13, F2, 19, 13, F2, 21, "trim"), d.box(13, F2 + 4, 18, 13, F2 + 4, 22, "trim")
# Beams, chains and clothes
for z in range(13, 29, 3):
    d.box(2, 16, z, 12, 16, z, log("wood_beam", "x"))
COATS = ["brown", "blue", "gray", "green", "black", "orange", "light_gray", "cyan"]
number = 0
for z in range(16, 29, 2):
    d.box(4, 15, z, 9, 15, z, STEEL)
    for x in range(4, 10):
        if (x + z // 2) % 2:
            continue
        number += 1
        bottom = {3: 2, 11: 3, 17: 2}.get(number, 8 + (x * 5 + z * 3) % 4)
        for y in range(bottom + 1, 15):
            d.set(x, y, z, CHAIN)
        if number == 8:                                      # one hook is empty
            d.set(x, bottom + 1, z, "hopper")
            continue
        colour = COATS[(number * 5) % 8]
        d.set(x, bottom, z, f"{colour}_wool")
        if number % 3 == 1:                                  # a long coat
            d.set(x, bottom + 1, z, f"{colour}_wool")
        elif number % 3 == 0:                                # the helmet hangs on top
            d.set(x, bottom + 1, z, ORANGE)
        if number in (3, 17):                                # somebody's own clothes, let down and never pulled up again
            d.set(x, bottom - 1, z, slab("spruce", top=True))
        for side, dz in (("south", 1), ("north", -1)):
            if (number + dz) % 3:
                d.set(x, bottom, z + dz, f"{colour}_wall_banner[facing={side}]")
# Benches, and the hooks along the wall to which the chains came down
for z in (16, 22, 25):
    d.box(5, 1, z, 8, 1, z, lambda x, y, z: d.get(x, y, z) or slab("spruce", top=True))
for z in range(14, 29, 2):
    if z not in (20,):
        d.set(12, 2, z, "tripwire_hook[facing=west]")
        d.box(12, 3, z, 12, 9, z, CHAIN)
d.box(9, 1, 19, 12, 1, 19, BARS), d.box(9, 1, 21, 12, 1, 21, BARS)
for z in (14, 18, 22, 26):
    d.set(7, 17, z, LAMP)
for z in (15, 19, 23, 27):
    d.set(11, F2, z, LAMP)
d.loot(12, 1, 28, "home", "west"), d.set(11, 1, 28, "red_carpet")
locker(d, 4, 1, 28, "north"), locker(d, 9, 1, 28, "north")
for x in range(3, 10, 2):
    d.set(x, 1, 12, GREY), d.set(x, 2, 12, GREY), d.set(x, 1, 13, "iron_trapdoor[facing=south,half=bottom,open=true]"), d.set(x, 2, 13, "iron_trapdoor[facing=south,half=top,open=true]")


# ------------------------------------------------------------------------------------------------ Lamp room

d.clear(10, 1, 11, 11, 3, 11)
# The rack: fifteen places, fourteen lamps
d.box(2, 1, 3, 12, 5, 3, "spruce_planks")
for i, x in enumerate(range(3, 12, 2)):
    for y in (1, 3, 5):
        d.set(x, y, 3, LAMP if (i, y) != (3, 3) else None)
        if (i, y) == (3, 3):
            d.clear(x, y, 3, x, y, 3)
d.box(2, 1, 5, 2, 1, 10, "wood"), d.box(2, 2, 5, 2, 2, 10, lambda x, y, z: "lightning_rod[facing=up]" if z % 2 else "flower_pot" if z == 8 else None)
d.box(4, 1, 7, 8, 1, 7, "wood"), d.set(9, 1, 7, "wood_fence_gate[facing=north,open=true]"), d.set(3, 1, 7, None)
d.set(5, 2, 7, "orange_carpet"), d.set(7, 2, 7, "white_carpet")
for x in (4, 8):
    d.box(x, 2, 7, x, 4, 7, "spruce_fence")
d.box(4, 5, 7, 8, 5, 7, "spruce_planks")
for x in (5, 6, 7):                                          # brass tallies on the board over the counter
    d.set(x, 5, 8, "stone_button[face=wall,facing=south]")
d.set(6, 6, 9, LAMP), d.set(6, 6, 5, LAMP)
d.loot(12, 1, 10, "tools", "west"), d.set(12, 2, 9, "orange_wall_banner[facing=west]")
d.set(12, 1, 9, "barrel[facing=up]")
d.box(4, 7, 4, 10, 7, 8, lambda x, y, z: "glass" if x not in (4, 7, 10) else None)
d.box(3, 8, 3, 11, 8, 9, lambda x, y, z: None)


# ------------------------------------------------------------------------------------------------ Wages hall

d.clear(30, 1, 29, 31, 3, 29)
d.box(34, 1, 30, 34, 1, 37, "dark_oak_planks"), d.box(34, 2, 30, 34, 4, 37, lambda x, y, z: BARS if z in (31, 32, 35, 36) else "dark_oak_planks")
for z in (31, 32, 35, 36):
    d.set(34, 1, z, "barrel[facing=east]"), d.set(34, 4, z, "dark_oak_planks")
    if z % 2 == 0 or z == 31:
        d.set(33, 1, z, None)
d.clear(34, 2, 32, 34, 2, 32), d.clear(34, 2, 35, 34, 2, 35)
d.set(34, 2, 32, "stone_button[face=floor,facing=east]"), d.set(34, 2, 35, "white_carpet")
d.clear(36, 1, 29, 36, 2, 29), d.door(36, 1, 29, "south", open=True)
for z in (32, 35):
    d.set(35, 1, z, None), d.set(36, 1, z, stairs("dark_oak", "east"))
# The safe stands open
d.box(37, 1, 30, 38, 3, 30, STEEL), d.loot(38, 1, 30, "treasure", "south"), d.set(37, 1, 30, STEEL), d.set(38, 2, 30, STEEL)
d.set(38, 1, 31, None), d.set(37, 2, 31, "stone_button[face=wall,facing=south]")
d.box(38, 1, 34, 38, 3, 34, "chiseled_bookshelf[facing=west]"), d.box(38, 1, 37, 38, 3, 37, "chiseled_bookshelf[facing=west]")
d.box(28, 1, 33, 28, 1, 36, lambda x, y, z: stairs("spruce", "west") if z != 35 else None)
for z in (33, 36):                                           # where the queue went
    d.set(32, 1, z, POST)
d.set(31, 1, 34, None)
d.set(31, 5, 33, LAMP), d.set(36, 5, 33, LAMP), d.set(28, 1, 30, "potted_fern"), d.set(28, 1, 30, "decorated_pot")
d.box(30, 1, 31, 31, 1, 37, "red_carpet")
# Its roof is a terrace
d.clear(32, F1 + 1, 29, 32, F1 + 2, 29), d.door(32, F1 + 1, 29, "south", open=True)
d.box(29, F1 + 1, 36, 30, F1 + 1, 36, slab("wood", top=True)), d.set(28, F1 + 1, 36, stairs("wood", "west")), d.set(31, F1 + 1, 36, stairs("wood", "east")), d.set(29, F1 + 2, 36, "flower_pot")
for x in (34, 36):
    d.box(x, F1 + 1, 36, x + 1, F1 + 1, 36, "barrel[facing=up]"), d.set(x, F1 + 2, 36, "potted_dead_bush"), d.set(x + 1, F1 + 2, 36, "potted_cactus")


# ------------------------------------------------------------------------------------------------ Hallway, weigh office

d.box(28, 1, 22, 33, 5, 22, WHITE)
d.clear(35, 1, 22, 36, 3, 22)
d.clear(32, 1, 22, 32, 2, 22), d.door(32, 1, 22, "north", open=True)
# Time clock and the racks with everybody's card
d.box(33, 1, 28, 35, 1, 28, "dark_oak_planks"), d.set(34, 2, 28, "target"), d.set(33, 2, 28, "chiseled_bookshelf[facing=north]"), d.set(35, 2, 28, "chiseled_bookshelf[facing=north]")
d.box(38, 1, 24, 38, 1, 28, stairs("spruce", "east")), d.set(28, 1, 28, "barrel[facing=up]"), d.set(28, 2, 28, "potted_fern")
d.box(28, 1, 23, 28, 2, 23, GREY), d.set(31, 5, 25, LAMP), d.set(36, 5, 25, LAMP)
d.box(29, 1, 24, 37, 1, 25, lambda x, y, z: "orange_carpet" if z == 25 else None)
# The weigher sat in the bay
d.box(26, 1, 14, 26, 1, 19, "foundation"), d.box(27, 1, 14, 27, 1, 19, slab("dark_oak", top=True))
d.set(27, 2, 14, "barrel[facing=east]"), d.set(27, 2, 16, "lever[face=floor,facing=east]"), d.set(27, 2, 17, "lever[face=floor,facing=east]"), d.set(27, 2, 18, "flower_pot"), d.set(27, 2, 19, "white_carpet")
d.set(28, 1, 16, stairs("dark_oak", "east"))
d.box(30, 1, 12, 32, 1, 12, STEEL), d.box(30, 2, 12, 32, 4, 12, lambda x, y, z: WHITE if (x, y) != (31, 3) else "target"), d.set(31, 1, 13, "polished_blackstone"), d.set(31, 2, 13, "lever[face=floor,facing=north]")
d.box(33, 1, 14, 33, 3, 16, "chiseled_bookshelf[facing=west]"), d.set(33, 1, 18, "crafting_table"), d.loot(33, 1, 17, "office", "west")
d.box(29, 1, 20, 31, 1, 20, BARS), d.set(28, 1, 20, BARS), d.set(28, 1, 21, BARS)
d.set(30, 5, 16, LAMP)
d.clear(34, 1, 20, 34, 2, 20), d.door(34, 1, 20, "west", open=True)


# ------------------------------------------------------------------------------------------------ First aid

d.clear(35, 1, 11, 35, 2, 11), d.door(35, 1, 11, "north", open=True)
for z in (3, 6, 9):
    d.bed(37, 1, z, "east"), d.set(38, 1, z - 1, "quartz_block")
    d.box(35, 4, z + 1, 38, 4, z + 1, "iron_bars") if z < 9 else None
    d.box(36, 1, z + 1, 38, 3, z + 1, "white_stained_glass_pane") if z < 9 else None
d.set(38, 2, 2, "flower_pot"), d.set(38, 2, 5, "potted_poppy")
d.box(28, 1, 2, 33, 1, 2, "quartz_block"), d.set(29, 1, 2, "water_cauldron[level=3]"), d.set(31, 2, 2, "brewing_stand"), d.set(32, 2, 2, "flower_pot")
d.box(28, 1, 10, 32, 1, 10, "quartz_block"), d.loot(33, 1, 10, "medical", "north"), d.box(30, 2, 10, 32, 3, 10, lambda x, y, z: WHITE if y == 2 or x == 31 else "green_concrete")
d.box(31, 1, 5, 31, 1, 7, slab("smooth_quartz", top=True)), d.set(31, 2, 7, "white_carpet"), d.set(33, 1, 6, stairs("birch", "east"))
d.set(31, 5, 6, LAMP), d.set(36, 5, 6, LAMP)
d.set(30, 1, 6, None)


# ------------------------------------------------------------------------------------------------ Offices on the first floor

d.clear(34, F1 + 1, 12, 34, F1 + 2, 12), d.door(34, F1 + 1, 12, "west", open=True)
d.box(28, F1 + 1, 20, 33, F2 - 1, 20, WHITE), d.clear(32, F1 + 1, 20, 32, F1 + 2, 20), d.door(32, F1 + 1, 20, "south", open=True)
# The manager: a big desk, a carpet, a lump of what it was all about under glass
d.box(29, F1 + 1, 14, 32, F1 + 1, 18, lambda x, y, z: "orange_carpet" if x in (29, 32) or z in (14, 18) else "gray_carpet")
d.box(29, F1 + 1, 16, 31, F1 + 1, 16, "dark_oak_planks"), d.set(30, F1 + 1, 15, stairs("dark_oak", "north")), d.set(30, F1 + 1, 18, stairs("spruce", "south"))
d.set(29, F1 + 2, 16, "white_carpet"), d.set(31, F1 + 2, 16, "flower_pot")
d.set(33, F1 + 1, 17, "polished_blackstone"), d.set(33, F1 + 2, 17, "raw_copper_block"), d.set(33, F1 + 3, 17, "glass")
d.box(28, F1 + 1, 19, 30, F1 + 3, 19, "chiseled_bookshelf[facing=north]"), d.loot(33, F1 + 1, 19, "office", "west")
d.set(30, F2 - 1, 15, LAMP), d.set(30, F2 - 1, 24, LAMP), d.set(36, F2 - 1, 25, LAMP)
# The clerks, facing each other
for z in (23, 26):
    d.box(29, F1 + 1, z, 30, F1 + 1, z, "wood"), d.set(29, F1 + 2, z, "white_carpet"), d.set(30, F1 + 2, z, "flower_pot" if z == 23 else "stone_button[face=floor,facing=east]")
    d.set(28, F1 + 1, z, stairs("spruce", "west")), d.set(31, F1 + 1, z, stairs("spruce", "east"))
d.box(28, F1 + 1, 21, 30, F1 + 3, 21, "chiseled_bookshelf[facing=south]")
# Washroom
d.box(34, F1 + 1, 22, 34, F2 - 1, 28, WHITE), d.clear(34, F1 + 1, 25, 34, F1 + 2, 25), d.door(34, F1 + 1, 25, "east", open=True)
d.box(35, F1, 23, 38, F1, 28, TILE)
for z in (23, 28):
    d.set(38, F1 + 1, z, stairs("quartz", "east")), d.set(37, F1 + 1, z, None)
    d.box(37, F1 + 1, 24 if z == 23 else 27, 38, F1 + 2, 24 if z == 23 else 27, WHITE)
d.set(35, F1 + 1, 28, "water_cauldron[level=1]"), d.set(35, F1 + 2, 23, None), d.set(35, F1 + 1, 23, "barrel[facing=up]")


# ------------------------------------------------------------------------------------------------ The drawing office

d.clear(27, F2 + 1, 14, 27, F2 + 3, 26), d.box(27, F2 + 1, 20, 27, F2 + 4, 20, "accent"), d.box(27, F2, 14, 27, F2, 26, "floor")
d.clear(34, F2 + 1, 20, 34, F2 + 2, 20), d.door(34, F2 + 1, 20, "west", open=True)
d.box(34, F2 + 1, 23, 34, 16, 28, WHITE), d.clear(34, F2 + 1, 26, 34, F2 + 2, 26), d.door(34, F2 + 1, 26, "east", open=True)
# The pit, in terraces, as they had planned it
# Half a block for each terrace, low enough to look down into it
X1, Z1, X2, Z2 = 16, 15, 24, 25
for x in range(X1, X2 + 1):
    for z in range(Z1, Z2 + 1):
        ring = min(x - X1, X2 - x, z - Z1, Z2 - z)
        if x <= 18 and 19 <= z <= 21:                        # here the terraces stop short
            ring = 0
        if ring == 0:
            d.set(x, F2 + 1, z, "smooth_sandstone")
        elif ring == 1:
            d.set(x, F2 + 1, z, slab("mud_brick"))
        elif ring == 2:
            d.set(x, F2, z, "granite")
        else:
            d.set(x, F2, z, slab("dark_prismarine" if z > 20 else "polished_blackstone"))
# What lies there has a cloth over it
d.box(17, F2 + 2, 19, 18, F2 + 2, 21, "white_wool"), d.set(17, F2 + 3, 20, "white_carpet"), d.set(18, F2 + 3, 20, "white_carpet")
d.set(16, F2 + 2, 20, "white_wool")
# The haul road on the model, and its little trucks
for x, z in ((18, 17), (22, 17), (22, 20), (22, 23)):
    d.set(x, F2 + 1, z, f"stone_button[face=floor,facing={'east' if z == 17 else 'north'}]")
# The lamp that is missing from the rack
d.set(14, F2 + 1, 23, "spruce_planks"), d.set(14, F2 + 2, 23, LAMP), d.set(14, F2 + 1, 24, stairs("spruce", "south"))
# Drawing boards by the windows, in a row, each with its stool
for x in (15, 18, 22, 25):
    d.set(x, F2 + 1, 13, stairs("birch", "north")) if x in (18, 22) else None
for x in range(29, 34, 3):
    for z in (14, 17, 24):
        d.set(x, F2 + 1, z, "cartography_table" if (x + z) % 2 else "birch_planks"), d.set(x + 1, F2 + 1, z, "birch_planks")
        d.set(x, F2 + 2, z, "white_carpet"), d.set(x + 1, F2 + 2, z, "white_carpet" if x == 29 else "light_blue_carpet")
        d.set(x, F2 + 1, z + 1, stairs("spruce", "south"))
d.box(28, F2 + 1, 27, 28, F2 + 2, 28, "barrel[facing=east]"), d.box(28, F2 + 1, 12, 28, F2 + 3, 12, "chiseled_bookshelf[facing=south]")
d.box(33, F2 + 1, 27, 33, F2 + 1, 28, "barrel[facing=west]"), d.set(33, F2 + 2, 28, "potted_fern")
for x, z in ((30, 15), (30, 25)):
    d.set(x, TOP - 1, z, LAMP)
# Where the plans were kept
d.box(35, F2 + 1, 23, 38, F2 + 3, 23, "chiseled_bookshelf[facing=south]"), d.box(36, F2 + 1, 26, 37, F2 + 1, 26, "dark_oak_planks"), d.set(36, F2 + 2, 26, "white_carpet")
d.loot(38, F2 + 1, 28, "books", "west"), d.set(36, TOP - 1, 26, LAMP), d.box(35, F2 + 1, 28, 35, F2 + 2, 28, "barrel[facing=north]")


# ------------------------------------------------------------------------------------------------ Outside

for x in (2, 3, 4, 10, 11, 12):                              # bicycle racks
    d.set(x, 1, 40, "iron_trapdoor[facing=north,half=bottom,open=true]")
for x in (37,):
    d.box(x, 1, 40, x, 13, 40, "polished_deepslate_wall"), d.set(x, 14, 40, slab("polished_blackstone"))
    d.box(x + 1, 11, 40, x + 2, 13, 40, lambda x, y, z: BLACK if y == 12 else ORANGE)
mast(d, 13, 0, 9, ("east",)), mast(d, 27, 0, 9, ("west",)), mast(d, 13, 40, 9, ("east",)), mast(d, 27, 40, 9, ("west",))
for x in (28, 29):
    d.set(x, 1, 40, stairs("wood", "north"))
d.box(3, 1, 0, 5, 1, 0, "barrel[facing=up]"), d.box(3, 2, 0, 4, 2, 0, "orange_terracotta"), d.set(8, 1, 0, "oak_log[axis=x]"), d.box(9, 1, 0, 11, 1, 0, "oak_log[axis=x]")

# Floors in the doorways, light ceilings where the roof would show
for x1, z1, x2, z2 in ((1, 29, 13, 38), (1, 2, 13, 11), (1, 11, 13, 29), (27, 29, 39, 38), (27, 1, 39, 11), (27, 11, 39, 29)):
    d.walls(x1, 0, z1, x2, 0, z2, "smooth_stone")
for x1, z1, x2, z2, y in ((2, 30, 12, 37, 6), (2, 3, 12, 10, 6), (28, 30, 38, 37, 5), (28, 2, 38, 10, 5), (28, 12, 33, 28, 5), (35, 23, 38, 28, 5), (28, 12, 33, 28, 10), (35, 23, 38, 28, 10),
                          (14, 13, 26, 27, 16), (28, 12, 33, 28, 16), (35, 23, 38, 28, 16)):
    d.box(x1, y, z1, x2, y, z2, lambda x, y, z: None if d.get(x, y, z) or "glass" in (d.get(x, y + 1, z) or "") else slab("smooth_quartz", top=True))
# Over the first aid room they dried the sheets
d.clear(35, F1 + 1, 11, 35, F1 + 2, 11), d.door(35, F1 + 1, 11, "north", open=True)
for z in (4, 7):
    for x in (30, 36):
        d.box(x, F1 + 1, z, x, F1 + 3, z, "spruce_fence")
    d.box(31, F1 + 3, z, 35, F1 + 3, z, "iron_chain[axis=x]")
    for x in (31, 32, 34) if z == 4 else (32, 33):
        d.set(x, F1 + 2, z, "white_wool" if x != 33 else "light_blue_wool")
d.set(37, F1 + 1, 9, "barrel[facing=up]"), d.box(29, F1 + 1, 9, 31, F1 + 1, 9, stairs("spruce", "south"))

d.mark(20, 1, 0, "road", "north")
d.save()
