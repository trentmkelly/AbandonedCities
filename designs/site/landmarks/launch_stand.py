"""The grandstand from which people watched the rockets leave, and the meadow in front of it, given up in a hurry.

  South   front with two flights of stairs up to the gallery; kiosk, cushions, toilets under the seats; a passage through the middle
  Middle  eight rows of benches under a roof that reaches forward; the commentator's box above them
  North   telescopes along the rail, flag poles, and the meadow: blankets, chairs, cool boxes
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, SIDES, slab, stairs
from launch_kit import BARS, BLACK, GREY, LAMP, ORANGE, PALE, QUARTZ, STEEL, WHITE, Pen, button, lever

d = Design("launch_stand", "Grandstand", size=41, world="site")
pen = Pen(d)
rnd = d.random
W, E = 4, 36
Z0, ROWS = 17, 8
GALLERY = 9

d.box(0, 0, 0, 40, 0, 40, "grass")
d.box(0, 0, 14, 40, 0, 16, "paving")
d.box(0, 0, 17, 3, 0, 40, "paving")
d.box(37, 0, 17, 40, 0, 40, "paving")
d.box(0, 0, 36, 40, 0, 40, "paving")
d.box(18, 0, 36, 22, 0, 40, "paving_2")
d.box(0, 0, 14, 40, 0, 14, "paving_2")

# ------------------------------------------------------------------------------------------------ The steps

for i in range(ROWS):
    y, z = 2 + i, Z0 + 2 * i
    d.box(W, y, z, E, y, z + 1, "trim")
    d.box(W, y - 1, z, E, y - 1, z, "trim")
    for x in range(W + 1, E):
        if x in (11, 12, 28, 29):                                 # Gangways
            d.set(x, y, z, stairs("trim", "south"))
            continue
        d.set(x, y + 1, z + 1, stairs("wood", "south") if (x * 7 + i * 3) % 11 else None)
d.box(W, 1, Z0, E, 1, Z0 + 1, "foundation")
for x in (11, 12, 28, 29):
    d.set(x, 1, Z0 - 1, stairs("trim", "south"))
    for i in range(ROWS):
        d.blocks.pop((x, 3 + i, Z0 + 1 + 2 * i), None)
d.box(W, GALLERY, 33, E, GALLERY, 36, "floor")
for x in (W, E):                                                  # Cheeks
    for i in range(ROWS):
        y, z = 2 + i, Z0 + 2 * i
        d.box(x, 1, z, x, y + 1, z + 1, "wall")
        d.box(x, y + 2, z, x, y + 2, z + 1, "trim_slab")
    d.box(x, 1, 33, x, GALLERY, 36, "wall")
# Things left on the benches
for x, i, thing in ((7, 2, "orange_carpet"), (8, 2, "orange_carpet"), (16, 4, "white_carpet"), (24, 1, "flower_pot"), (32, 5, "orange_carpet"), (33, 3, "light_blue_carpet"), (20, 6, "red_carpet")):
    d.set(x, 3 + i, Z0 + 2 * i, thing)

# The passage
d.clear(18, 1, Z0 - 1, 22, 3, 36)
d.clear(18, 1, Z0, 22, 12, Z0 + 7)
d.box(18, 0, Z0, 22, 0, 36, "paving")
for x in (17, 23):
    for z in range(Z0, 36):
        top = 2 + (z - Z0) // 2
        d.box(x, 1, z, x, top + 1 if z < Z0 + 8 else top - 1, z, "wall")
        if z < Z0 + 8:
            d.set(x, top + 2, z, "trim_slab")
d.box(17, 5, Z0 + 8, 23, 5, Z0 + 8, "trim")
d.box(18, 6, Z0 + 8, 22, 6, Z0 + 8, "trim")
d.box(18, 7, Z0 + 8, 22, 7, Z0 + 8, BARS)
d.box(18, 4, Z0 + 8, 22, 4, 35, WHITE)
for z in (27, 32):
    d.set(20, 4, z, LAMP)

# ------------------------------------------------------------------------------------------------ The rooms below

d.box(W, 1, 25, E, 4, 25, "wall")
d.clear(18, 1, 25, 22, 3, 25)
d.box(W, 1, 35, E, GALLERY, 35, "wall")
d.box(W, 1, 35, E, 1, 35, "foundation")
d.clear(18, 1, 35, 22, 3, 35)
d.box(W + 1, 4, 26, 16, 4, 34, WHITE)
d.box(24, 4, 26, E - 1, 4, 34, WHITE)
d.box(W + 1, 0, 26, 16, 0, 34, lambda x, y, z: "white_terracotta" if (x + z) % 2 else "orange_terracotta")
d.box(24, 0, 26, 30, 0, 34, "floor")
d.box(31, 0, 26, E - 1, 0, 34, "light_blue_terracotta")
# Kiosk: hatches to the passage and to the street
d.box(17, 2, 28, 17, 3, 32, "air")
d.box(17, 1, 28, 17, 1, 32, WHITE)
d.box(8, 2, 35, 13, 3, 35, "air")
d.box(8, 1, 35, 13, 1, 35, WHITE)
d.box(7, 4, 36, 14, 4, 37, lambda x, y, z: ("orange_wool" if x % 2 else "white_wool") if z == 36 else None)
for x in range(7, 15):
    d.set(x, 4, 37, ("orange_carpet" if x % 2 else "white_carpet") if d.get(x, 3, 37) else None)
d.door(17, 1, 26, "west")
d.box(5, 1, 26, 5, 2, 30, "barrel[facing=east]")
d.box(7, 1, 26, 12, 1, 26, lambda x, y, z: "smoker[facing=south,lit=false]" if x in (8, 10) else "birch_planks")
d.set(7, 2, 26, "cauldron")
d.set(11, 2, 26, "cake[bites=2]")
d.set(12, 2, 26, "flower_pot")
d.box(14, 1, 26, 14, 2, 26, "light_blue_concrete")
d.box(9, 1, 30, 13, 1, 30, "barrel[facing=up]")
d.set(10, 2, 30, "white_carpet")
d.set(12, 2, 30, "flower_pot")
for x, thing in ((9, "flower_pot"), (11, "white_carpet"), (12, "cake[bites=0]")):
    d.set(x, 2, 35, thing)
d.set(17, 2, 30, "flower_pot")
d.loot(5, 1, 33, "kitchen", "east")
d.loot(16, 1, 34, "shop", "north")
d.set(8, 4, 31, LAMP)
d.set(14, 4, 31, LAMP)
# Cushions, and the chair of the one who handed them out
d.box(30, 1, 26, 30, 3, 34, WHITE)
d.door(23, 1, 29, "east")
for z in (26, 27, 28):
    for n, x in enumerate((26, 27, 28, 29)):
        if (x + z) % 4:
            d.box(x, 1, z, x, 1 + (x * z) % 3, z, ["orange_wool", "white_wool", "light_gray_wool"][(x + z) % 3])
pen.table(26, 1, 32, 28, 32, top="birch_slab", thing="white_carpet")
pen.chair(27, 1, 33, "north", "birch")
d.set(28, 2, 32, "flower_pot")
d.set(29, 1, 34, "barrel[facing=up]")
d.set(27, 4, 30, LAMP)
d.loot(24, 1, 34, "warehouse", "north")
# Toilets
d.door(36, 1, 30, "west")
d.set(37, 3, 30, LAMP)
d.set(36, 3, 30, "wall")
for z in (26, 28):
    pen.toilet(31, 1, z, "east")
    d.box(31, 1, z + 1, 32, 2, z + 1, WHITE)
pen.toilet(31, 1, 33, "east")
for z in (32, 33):
    d.set(35, 1, z, "cauldron")
d.set(33, 4, 30, LAMP)

# The loft between the ceilings and the seats, up a ladder from the kiosk and from the cushions: flags, ropes, a bed of pigeon keepers
for x, side in ((16, "west"), (24, "east")):
    d.box(x, 1, 33, x, 4, 33, f"ladder[facing={side}]")
d.set(16, 1, 34, "barrel[facing=north]")
for x in (17, 23):
    d.clear(x, 5, 32, x, 6, 34)
d.box(5, 5, 33, 7, 5, 34, "hay_block")
d.box(8, 5, 34, 9, 5, 34, "birch_fence")
d.box(5, 6, 34, 5, 6, 34, "orange_carpet")
d.set(12, 5, 34, slab("spruce"))
for x, colour in ((27, "orange"), (28, "orange"), (30, "white"), (31, "white"), (33, "orange")):
    d.set(x, 5, 34, colour + "_wool")
    if x % 3 == 0:
        d.set(x, 6, 34, "white_wool")
d.set(35, 5, 33, "cartography_table")
d.loot(35, 5, 34, "books", "west")
d.set(20, 5, 34, "orange_wool")
# And the dark under the first rows, where everything lands that falls through the seats
for x, things in ((9, ((6, "orange_carpet"), (8, "flower_pot"), (12, "birch_button[face=floor,facing=north]"), (14, "white_carpet"), (15, "red_carpet"))),
                  (25, ((26, "light_blue_carpet"), (27, "birch_button[face=floor,facing=east]"), (31, "orange_carpet"), (33, "flower_pot"), (34, "white_wool")))):
    d.clear(x, 1, 25, x, 2, 25)
    d.door(x, 1, 25, "north", "spruce", open=True)
    d.box(x - 4 if x < 20 else 24, 0, 20, 16 if x < 20 else 35, 0, 24, "gravel")
    for n, (a, thing) in enumerate(things):
        d.set(a, 1, 22 + n % 3, thing)
d.loot(35, 1, 23, "home", "west")
d.set(9, 1, 26, "air")

# ------------------------------------------------------------------------------------------------ The front in the south

for x in (4, 10, 16, 24, 30, 36):
    d.box(x, 1, 36, x, GALLERY, 36, lambda x, y, z: "foundation" if y < 2 else "accent")
for x in range(5, 36):
    if d.get(x, GALLERY, 36) == "floor":
        d.set(x, GALLERY, 36, "trim")
        d.set(x, GALLERY - 1, 36, stairs("trim", "north", top=True))
for x1, x2 in ((11, 15), (25, 29)):
    d.box(x1, 6, 35, x2, 7, 35, "glass_pane")
    d.box(x1, 5, 36, x2, 5, 36, slab("trim", top=True))
d.box(25, 2, 35, 28, 3, 35, "glass_pane")
d.box(32, 3, 35, 34, 3, 35, "glass_pane")
d.box(17, 4, 36, 23, 4, 36, "trim")
pen.sign(pen.face("south", 36), 17, 5, 7, 9, panel=WHITE, margin=0)
d.box(17, 14, 36, 23, 14, 36, slab("trim"))
for side, x0 in (("east", 3), ("west", 37)):                      # Two flights that meet in the middle
    step = 1 if side == "east" else -1
    pen.flight(x0, 1, 39 if side == "west" else 38, side, 9, width=2, material="trim")
    for i in range(9):
        x = x0 + step * i
        if i > 6:
            d.box(x, 1, 38, x, i, 39, "foundation")
        for y in range(1, i):
            if i <= 6:
                d.blocks.pop((x, y, 38), None)
                d.blocks.pop((x, y, 39), None)
    a, b = x0 + step * 9, x0 + step * 11
    d.box(a, GALLERY, 37, b, GALLERY, 39, "trim")
    d.box(a, 1, 39, a, GALLERY - 1, 39, "foundation")
    d.box(b, 1, 39, b, GALLERY - 1, 39, "foundation")
    pen.rail(a, GALLERY + 1, 39, b, 39, "trim_wall")
    pen.rail(b, GALLERY + 1, 37, b, 38, "trim_wall")
pen.rail(5, GALLERY + 1, 36, 35, 36, "trim_wall")
for a in (12, 13, 27, 28):
    d.clear(a, GALLERY + 1, 36, a, GALLERY + 1, 36)
for x in (W, E):
    d.box(x, GALLERY + 1, 33, x, GALLERY + 1, 36, "trim_wall")

# ------------------------------------------------------------------------------------------------ The roof


def under(z):
    """The layer of the roof, which rises towards the front."""
    return 17 - round((z - 14) * 0.13)


for z in range(14, 38):
    for x in range(W - 1, E + 2):
        y = under(z)
        rim = x in (W - 1, E + 1) or z in (14, 37)
        d.set(x, y, z, ORANGE if z == 14 else "trim" if rim else "roof")
    for x in (4, 12, 20, 28, 36) if z < 30 else (4, 12, 28, 36):  # Ribs, thicker towards the columns
        for n in range(1, 1 + round(1 + max(0, z - 20) / 9)):
            if z > 14:
                d.set(x, under(z) - n, z, PALE)
for x in range(W, E + 1, 4):
    if x % 8:
        d.set(x, under(18) - 1, 18, LAMP)
        d.set(x, under(27) - 1, 27, LAMP)
for x in (4, 12, 28, 36):
    d.box(x, GALLERY + 1, 34, x, under(34) - 1, 34, "accent")
    d.set(x, GALLERY + 1, 34, "foundation")
for x in (8, 32):                                                 # Loudspeakers
    d.box(x, under(15) - 2, 15, x, under(15) - 1, 15, BLACK)
    d.set(x, under(15) - 2, 14, "note_block")
    d.set(x, under(15) - 1, 14, "note_block")

# ---- The commentator's box, hung between roof and seats
d.box(16, GALLERY + 1, 29, 24, 14, 33, "air")
for x in range(16, 25):                                           # Its floor lies over the last rows
    for z in range(30, 34):
        d.set(x, GALLERY, z, "dark_oak_planks")
for z in (30, 33):
    d.box(16, GALLERY + 1, z, 24, GALLERY + 4, z, WHITE)
d.box(16, GALLERY + 1, 30, 16, GALLERY + 4, 33, WHITE)
d.box(24, GALLERY + 1, 30, 24, GALLERY + 4, 33, WHITE)
d.box(16, GALLERY - 1, 30, 24, GALLERY - 1, 30, "trim")
d.box(16, GALLERY, 30, 24, GALLERY, 30, ORANGE)
d.box(17, GALLERY + 2, 30, 23, GALLERY + 3, 30, "glass")
d.box(16, 14, 30, 24, 14, 33, lambda x, y, z: WHITE if y < under(z) else None)
d.clear(20, GALLERY + 1, 33, 20, GALLERY + 2, 33)
d.door(20, GALLERY + 1, 33, "north", "birch", open=True)
for x in range(17, 24):
    d.set(x, GALLERY + 1, 31, "dark_oak_slab[type=top]")
d.set(19, GALLERY + 2, 31, "lightning_rod[facing=up]")            # The microphone
d.set(20, GALLERY + 2, 31, "white_carpet")
d.set(21, GALLERY + 2, 31, "flower_pot")
d.set(17, GALLERY + 1, 31, "jukebox")
d.set(18, GALLERY + 1, 31, PALE)
d.set(18, GALLERY + 2, 31, lever("south"))
d.set(23, GALLERY + 1, 31, "note_block")
d.set(19, GALLERY + 1, 32, stairs("waxed_cut_copper", "south"))
d.set(22, GALLERY + 1, 32, stairs("dark_oak", "west"))            # Pushed back from the desk
d.set(17, GALLERY + 1, 32, "bookshelf")
d.loot(23, GALLERY + 1, 32, "treasure", "west")
d.set(20, GALLERY + 4, 32, LAMP)
# The gallery behind it
for x in (7, 8, 32, 33):
    d.set(x, GALLERY + 1, 35, stairs("wood", "south"))
d.set(15, GALLERY + 1, 35, "barrel[facing=up]")
d.set(25, GALLERY + 1, 35, "potted_fern")

# ------------------------------------------------------------------------------------------------ Telescopes and flags

for x in range(0, 41):
    if x not in (11, 12, 19, 20, 21, 28, 29, 0, 40):
        d.set(x, 1, 14, "trim_wall")
for x in (5, 8, 15, 25, 32, 35):
    d.set(x, 1, 15, slab("polished_andesite"))
    d.set(x, 1, 14, GREY)
    d.set(x, 2, 14, "andesite_wall")
    d.set(x, 3, 14, f"lightning_rod[facing={'north' if x != 25 else 'up'}]")


def flag(x, z, high, colours, side):
    """A pole and a flag of wool, blown to one side."""
    d.set(x, 1, z, GREY)
    d.box(x, 2, z, x, high, z, "iron_bars")
    d.box(x, 2, z, x, high, z, "andesite_wall")
    d.set(x, high + 1, z, "lightning_rod[facing=up]")
    for i in range(1, 5):
        for j in range(3):
            drop = (i + 1) // 3
            d.set(x + side * i, high - j - drop, z, colours[j % len(colours)] + "_wool")


flag(2, 11, 14, ("orange", "white", "orange"), 1)
flag(13, 12, 11, ("white", "orange", "white"), 1)
flag(27, 12, 11, ("orange", "orange", "white"), 1)
flag(34, 11, 14, ("white", "orange", "white"), 1)

# ------------------------------------------------------------------------------------------------ The meadow


def free(x, z):
    return 0 <= x < 41 and 0 <= z < 13 and d.get(x, 1, z) is None


def blanket(x, z, w, l, a, b=None):
    for i in range(w):
        for j in range(l):
            d.set(x + i, 1, z + j, (b if b and (i + j) % 2 else a) + "_carpet")


def box(x, z, colour):
    """A cool box with its lid."""
    d.set(x, 1, z, colour + "_concrete")
    d.set(x, 2, z, slab(QUARTZ))


blanket(3, 6, 4, 3, "red", "white")
box(7, 7, "light_blue")
d.set(4, 2, 7, None)
d.set(3, 1, 8, "flower_pot")
blanket(10, 2, 3, 3, "orange")
pen.chair(10, 1, 6, "north", "birch")
pen.chair(12, 1, 6, "north", "birch")
box(13, 4, "red")
blanket(17, 7, 3, 3, "light_blue", "white")
d.set(17, 1, 7, "cake[bites=5]")
box(16, 9, "orange")
blanket(23, 3, 4, 3, "yellow")
d.set(24, 1, 4, "flower_pot")
d.set(26, 1, 2, "jukebox")
pen.chair(22, 1, 7, "north", "spruce")
pen.chair(23, 1, 7, "north", "spruce")
pen.chair(25, 1, 8, "west", "spruce")                             # This one fell over as they got up
blanket(30, 6, 3, 4, "green", "lime")
box(33, 8, "light_blue")
d.set(31, 1, 9, "white_wool")
blanket(35, 2, 3, 3, "pink", "white")
pen.chair(34, 1, 4, "north", "birch")
d.set(38, 1, 4, "flower_pot")
blanket(6, 1, 2, 3, "purple")
d.set(5, 1, 2, "barrel[facing=up]")
blanket(14, 0, 2, 2, "white")
pen.chair(20, 1, 1, "south", "dark_oak")                          # Somebody had turned round to look at the others instead
for x, z, colour in ((9, 9, "orange"), (28, 10, "white"), (37, 8, "orange")):     # Parasols
    d.box(x, 1, z, x, 3, z, "birch_fence")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            d.set(x + dx, 4, z + dz, (colour if (dx + dz) % 2 == 0 else "white" if colour == "orange" else "orange") + "_wool")
    d.set(x, 5, z, colour + "_carpet")
for x, z, thing in ((15, 11, "orange_carpet"), (20, 13, "white_carpet"), (21, 16, "red_carpet"), (19, 22, "flower_pot"), (20, 27, "light_blue_carpet"), (22, 33, "orange_carpet"), (19, 38, "flower_pot"), (21, 37, "pink_carpet")):
    d.set(x, 1, z, thing)                                         # Hats and shawls on the way out
d.set(8, 1, 11, "white_concrete")                                 # A ball
for _ in range(60):
    x, z = rnd.randrange(41), rnd.randrange(13)
    if free(x, z):
        d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "oxeye_daisy", "dandelion", "poppy"]))
d.loot(39, 1, 6, "home", "west")

for x, z in ((1, 18), (39, 18), (1, 38), (39, 38)):
    pen.lamp_post(x, 1, z, 5, ("east",) if x < 20 else ("west",))
for z in (22, 26):
    d.set(2, 1, z, stairs("wood", "east"))
    d.set(38, 1, z, "barrel[facing=up]")
d.save()
