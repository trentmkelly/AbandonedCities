"""The carousel of the old park: two decks, and hardly a horse among the large ones.

Below ride a snail, a goose and a crab, with horses between them; the organ plays towards the entrance. Stairs wind up inside the drum of mirrors
to the second deck: a fish, two horses, a sleigh, a rabbit, a pig, a frog and a bear. A hatch in the lower deck leads down to the great
wheel that turned it all.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, stairs, turned
from park_kit import *

d = Design("park_carousel", "Carousel of the old park", size=25, world="site")
rnd = d.random
C, LOW, HIGH, EAVES = 12, 1, 6, 11
GOLD, POLE, POST = "waxed_cut_copper", "birch_fence", "quartz_pillar[axis=y]"

# ---------------------------------------------------------------- the ground
for x in range(25):
    for z in range(25):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "paving_2" if 11.2 < r <= 12.3 else "paving" if r <= 11.2 or abs(x - C) <= 3 and z > C else "grass")
# the pit of the machine
ring(d, C, -4, C, -1, 6.6, "smooth_stone")
for y in (-3, -2, -1):
    ring(d, C, y, C, -1, 5.6, "air"), ring(d, C, y, C, 5.6, 6.6, "foundation")
ring(d, C, 0, C, -1, 9.5, "foundation")

# ---------------------------------------------------------------- decks and drum
ring(d, C, LOW, C, -1, 9.4, "wood"), ring(d, C, LOW, C, 8.6, 9.4, PINK)
ring(d, C, LOW, C, 9.4, 10.4, slab("trim"))
ring(d, C, HIGH, C, -1, 8.9, "wood")
for x, z, r, a in polar(C, C, 9.4):
    if r > 8.35:
        d.set(x, HIGH, z, YELLOW if int((a + 6) / 12) % 2 else PINK)
for x, z, r, a in polar(C, C, 3.7):
    if r > 2.9:
        for y in range(LOW + 1, EAVES + 1):
            mirror = int((a + 11.25) / 22.5) % 2
            foot, head = y in (LOW + 1, HIGH + 1), y in (HIGH - 1, EAVES)
            d.set(x, y, z, WHITE if y == HIGH else "smooth_quartz" if foot else YELLOW if head else "light_blue_stained_glass" if mirror else PINK if y % 2 else WHITE)
    else:
        d.box(x, LOW + 1, z, x, EAVES, z, None)
for k in range(8):                                             # the posts that carry both roofs
    a = math.radians(45 * k + 22.5)
    x, z = round(C + 8.6 * math.cos(a)), round(C + 8.6 * math.sin(a))
    d.box(x, LOW + 1, z, x, HIGH - 1, z, POST)
    x, z = round(C + 8.1 * math.cos(a)), round(C + 8.1 * math.sin(a))
    d.box(x, HIGH + 1, z, x, EAVES, z, POST)
for x, z, r, a in polar(C, C, 8.95):                           # a rail round the upper deck
    if r > 7.95 and d.get(x, HIGH + 1, z) is None:
        d.set(x, HIGH + 1, z, "birch_fence")
spiral(d, C, LOW, C, HIGH - LOW, start=8, core=GOLD, step="wood")
for y in range(LOW + 1, HIGH):
    d.set(C, y, C, YELLOW)
d.box(C - 1, HIGH, C - 1, C + 1, EAVES, C + 1, None), d.box(C - 1, HIGH, C - 1, C + 1, HIGH, C + 1, "wood"), d.box(C, HIGH + 1, C, C, EAVES + 4, C, "stripped_birch_log[axis=y]")
d.clear(C, 2, C - 4, C, 3, C - 3)            # doors: below to the north, above to the south
d.box(C - 1, 4, C - 3, C + 1, 4, C - 3, GOLD)
for x in (C - 3,):
    d.clear(x, HIGH + 1, C, x, HIGH + 2, C), d.box(x, HIGH, C, x, HIGH, C, "wood")

# ---------------------------------------------------------------- the striped roof
for x, z, r, a in polar(C, C, 10.4):
    if r > 9.4:
        d.set(x, EAVES, z, LAMP if int((a + 5) / 10) % 3 == 0 else YELLOW if int((a + 5) / 10) % 3 == 1 else "light_blue_stained_glass")
    elif r > 3.7:
        d.set(x, EAVES, z, WHITE if int((a + 15) / 30) % 2 else PINK)
cone(d, C, EAVES + 1, C, 9.9, 5, [PINK, WHITE, YELLOW, WHITE], 16, bend=1.35, turn=11.25)
d.set(C, EAVES + 6, C, YELLOW), d.set(C, EAVES + 7, C, "lightning_rod[facing=up]")

# ---------------------------------------------------------------- the animals, drawn with their heads to the east
CARPET = "%s_carpet"


def animal(name, x, y, z, turns, top, colour="white"):
    """Puts an animal with its middle at x, z and its feet on layer y; its pole goes up to layer `top`."""
    p = {}

    def box(x1, y1, z1, x2, y2, z2, block):
        for a in range(x1, x2 + 1):
            for b in range(y1, y2 + 1):
                for c in range(z1, z2 + 1):
                    p[a, b, c] = block
    pole = (0, 0)
    if name == "snail":
        box(-2, 0, 0, 2, 0, 0, "yellow_terracotta"), box(2, 1, 0, 2, 1, 0, "yellow_terracotta")
        box(-2, 1, 0, 1, 3, 0, "magenta_concrete"), box(-1, 1, -1, 0, 3, 1, "magenta_concrete"), box(-2, 2, -1, 1, 2, 1, "magenta_concrete")
        for c in (-1, 1):
            p[-1, 2, c] = "orange_concrete"
            p[0, 2, c] = p[-1, 3, c] = PINK
            p[2, 2, c] = "birch_fence"
        p[2, 2, 0] = "yellow_terracotta"
        p[-2, 3, 0] = p[1, 3, 0] = None
        pole = None
    elif name == "goose":
        box(-1, 1, -1, 1, 1, 1, WHITE), box(-2, 1, 0, 1, 2, 0, WHITE), box(0, 0, 0, 0, 0, 0, "orange_terracotta"), box(-1, 2, -1, 0, 2, 1, WHITE)
        box(2, 1, 0, 2, 3, 0, WHITE), p.update({(3, 3, 0): "orange_concrete", (2, 3, 1): None, (-3, 2, 0): WHITE, (-1, 2, 1): "light_gray_concrete", (-1, 2, -1): "light_gray_concrete", (0, 2, 0): "light_blue_wool"})
        p[2, 2, 0] = "light_blue_wool"                         # a scarf
    elif name == "crab":
        box(-1, 1, -1, 1, 1, 1, "red_concrete"), box(-2, 1, 0, 2, 1, 0, "red_concrete"), box(-1, 2, 0, 1, 2, 0, "red_concrete")
        for a in (-2, 2):
            p[a, 0, -1] = p[a, 0, 1] = "red_terracotta"
            p[a + (1 if a > 0 else -1), 1, 1] = "red_terracotta"
            p[a + (1 if a > 0 else -1), 2, 1] = p[a + (1 if a > 0 else -1), 3, 1] = "red_concrete"
            p[a, 3, 1] = "red_concrete"
        p.update({(-1, 2, 1): WHITE, (1, 2, 1): WHITE, (0, 1, 1): WHITE, (-1, 3, 1): None})
    elif name == "fish":
        box(-1, 0, 0, 2, 2, 0, "orange_concrete"), box(0, 0, -1, 1, 2, 1, "orange_concrete"), box(0, 0, -1, 0, 2, 1, WHITE), box(3, 1, 0, 3, 1, 0, "red_concrete")
        box(-2, 1, 0, -2, 1, 0, WHITE), box(-3, 0, 0, -3, 2, 0, "orange_concrete"), p.update({(0, 3, 0): "orange_terracotta", (2, 2, 0): BLACK, (2, 1, 0): "orange_concrete"})
        pole = None
    elif name == "horse":
        other = {"white": "pink", "brown": "yellow", "black": "red", "light_gray": "light_blue"}[colour]
        body = {"brown": "brown_terracotta"}.get(colour, colour + "_concrete")
        box(-1, 1, 0, 1, 1, 0, body), p.update({(-1, 0, 0): body, (1, 0, 0): "birch_fence", (2, 1, 0): None, (1, 2, 0): body, (2, 3, 0): body, (1, 3, 0): other + "_wool", (-2, 1, 0): other + "_wool", (0, 1, 1): other + "_terracotta" if other != "light_blue" else "light_blue_wool"})
        p[0, 1, 0] = other + "_wool"
    elif name == "rabbit":
        box(-1, 0, 0, 1, 1, 0, "light_gray_wool"), p.update({(1, 2, 0): "white_wool", (1, 3, 0): "birch_fence", (-2, 1, 0): "white_wool", (1, 1, 0): "light_gray_wool"})
    elif name == "pig":
        box(-1, 1, 0, 1, 1, 0, "pink_wool"), p.update({(-1, 0, 0): "pink_terracotta", (1, 0, 0): "pink_terracotta", (1, 2, 0): "pink_wool", (2, 2, 0): "pink_terracotta"})
    elif name == "frog":
        box(-1, 0, 0, 1, 1, 0, "lime_concrete"), p.update({(1, 2, 0): "lime_concrete", (0, 0, 1): "green_concrete", (0, 0, -1): "green_concrete", (2, 1, 0): "red_concrete"})
    elif name == "bear":
        box(-1, 0, 0, 1, 1, 0, "brown_wool"), p.update({(1, 2, 0): "brown_wool", (1, 3, 0): "brown_wool", (2, 2, 0): "brown_terracotta", (0, 1, 1): "red_wool"})
    for (a, b, c), block in p.items():
        if block:
            for _ in range(turns):
                a, c = -c, a
            at = x + a, y + b, z + c
            if d.get(*at) is None:
                d.set(*at, turned(block, turns))
    if pole:
        h = y
        while h <= top:
            if d.get(x, h, z) is None:
                d.set(x, h, z, POLE)
            h += 1
    elif name:
        for h in range(y, top + 1):
            if d.get(x, h, z) is None:
                d.set(x, h, z, POLE)


def spot(angle, r):
    return round(C + r * math.cos(math.radians(angle))), round(C + r * math.sin(math.radians(angle)))


# everything runs clockwise: on the east side its head points south
low, high = LOW + 1, HIGH + 1
animal("snail", 18, low, 12, 1, HIGH - 1), animal("goose", 6, low, 12, 3, HIGH - 1), animal("crab", 12, low, 6, 2, HIGH - 1)
animal("horse", 17, low, 17, 2, HIGH - 1, "white"), animal("horse", 7, low, 17, 3, HIGH - 1, "brown"), animal("horse", 7, low, 7, 0, HIGH - 1, "black"), animal("horse", 17, low, 7, 1, HIGH - 1, "light_gray")
animal("fish", 12, high, 18, 2, EAVES - 1), animal("horse", 18, high, 12, 1, EAVES - 1, "black"), animal("horse", 6, high, 12, 3, EAVES - 1, "white")
animal("rabbit", 17, high, 17, 2, EAVES - 1), animal("pig", 7, high, 17, 3, EAVES - 1), animal("frog", 7, high, 7, 0, EAVES - 1), animal("bear", 17, high, 7, 1, EAVES - 1)
# the sleigh upstairs at the back, where somebody has slept
d.box(10, high, 6, 14, high, 6, "red_concrete"), d.set(10, high, 7, "red_concrete"), d.set(14, high, 7, stairs("crimson", "east")), d.set(14, high, 6, stairs("crimson", "east")), d.set(10, high + 1, 6, "red_concrete")
d.bed(12, high, 7, "west", "pink"), d.set(14, high + 1, 5, None), d.set(10, high + 1, 7, "candle[candles=3]"), d.loot(13, high, 5, "home", "south")
d.set(11, high + 1, 6, "flower_pot")

# ---------------------------------------------------------------- the organ
d.box(9, 2, 15, 15, 2, 16, "dark_oak_planks"), d.box(9, 2, 17, 15, 2, 17, None)
for i, h in enumerate((5, 4, 3, 4, 3, 4, 5)):               # its pipes
    d.box(9 + i, 3, 16, 9 + i, h, 16, GOLD if i % 2 == 0 else "dark_oak_planks")
d.box(11, 3, 16, 13, 3, 16, "note_block"), d.box(11, 2, 17, 13, 2, 17, stairs("dark_oak", "north", top=True)), d.box(11, 4, 16, 13, 4, 16, GOLD), d.set(12, 5, 16, "player_head[rotation=0]"), d.set(12, 4, 16, PINK)
d.set(9, 3, 17, "bell[attachment=single_wall,facing=north]"), d.set(15, 3, 17, "bell[attachment=single_wall,facing=north]")

# ---------------------------------------------------------------- down to the machine
HX, HZ = 8, 11
d.box(HX, -3, HZ, HX, LOW, HZ, "ladder[facing=east]"), d.box(HX - 1, -3, HZ, HX - 1, 0, HZ, "foundation")
for x, z, r, a in polar(C, C, 3.6):                            # the great wheel, its spokes, the little wheel, the motor
    if r > 2.7 or abs(x - C) < 1 or abs(z - C) < 1:
        d.set(x, -2, z, "oak_planks" if r <= 2.7 else GOLD if int(a / 15) % 2 else "waxed_copper_block")
d.box(C, -3, C, C, -1, C, "polished_deepslate")
d.box(16, -2, 12, 16, -2, 12, "waxed_copper_block"), d.box(16, -3, 12, 16, -3, 12, log("stripped_dark_oak_log", "y")), d.box(16, -3, 14, 16, -2, 14, "gray_concrete"), d.set(16, -3, 13, GOLD), d.set(15, -3, 15, "lever[face=floor,facing=north]")
d.set(12, -1, 8, LAMP), d.set(12, -1, 16, LAMP), d.loot(12, -3, 17, "tools", "north"), d.set(11, -3, 17, "barrel[facing=up]"), d.set(13, -3, 7, "crafting_table")
d.set(10, -3, 7, "hay_block[axis=y]"), d.set(9, -3, 8, "brown_carpet")

# ---------------------------------------------------------------- around it
for x, z, r, a in polar(C, C, 12.2):                           # a low fence, open to the south and the north
    if 11.3 < r <= 12.2 and not 60 < a < 120 and not 255 < a < 285:
        d.set(x, 1, z, "wood_fence" if int(a) % 4 else "wood_fence")
for x, z in ((8, 23), (16, 23), (2, 2), (22, 2)):
    lamp_post(d, x, z)
# the ticket booth: a small round tent of wood
d.box(20, 0, 20, 24, 0, 24, "paving_2")
for x in range(20, 25):
    for z in range(20, 25):
        d.blocks.pop((x, 1, z), None)
d.walls(21, 1, 21, 23, 3, 23, PINK)
for x, z in ((21, 21), (23, 21), (21, 23), (23, 23)):
    d.box(x, 1, z, x, 3, z, WHITE)
d.box(20, 4, 20, 24, 4, 24, lambda x, y, z: "yellow_wool" if (x + z) % 2 else "pink_wool"), d.box(21, 5, 21, 23, 5, 23, YELLOW), d.set(22, 6, 22, LAMP)
d.set(22, 2, 23, slab("birch", top=True)), d.set(22, 3, 23, "air"), d.door(21, 1, 22, "east", "birch"), d.set(23, 2, 22, "glass_pane"), d.loot(22, 1, 21, "shop", "south"), d.set(22, 2, 21, "air")
for x, z in ((1, 21), (2, 22), (3, 23), (1, 23), (22, 1), (1, 1), (23, 3), (1, 4)):
    d.set(x, 1, z, "flowering_azalea_leaves[persistent=true]" if (x + z) % 2 else "pink_tulip") if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" else None
bench(d, 4, 22, "north")
d.save()
