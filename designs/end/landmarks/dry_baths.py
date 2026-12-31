"""Baths with a view, one below the other.

  Ground   a round hall under a dome, tiled in blue, with a little water left; people of our size undressed here, in front of a mirror
  -6       a bowl over the void, filled with sand, raked in rings
  -12      a bowl of cushions, with a screen around it
  -18      a closed one, dark, where everybody sat with their back to the others
  Between  the changing rooms; look at the hooks, the benches and the mirrors
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), HERE]
from kit import Design, SIDES, log, opposite, slab, stairs
from rimwork import *

S, C = 19, 9
d = Design("dry_baths", "Baths over the void", type="rim", size=S, world="end")
WHITE, PILLAR = "smooth_quartz", "quartz_pillar[axis=y]"
RX, RZ = 9, 8                                   # The middle of the round hall
CELLS = [(x, z) for x in range(S) for z in range(S)]


def disc(cx, cz, r, inner=-1):
    return [(x, z) for x, z in CELLS if inner < math.hypot(x - cx, z - cz) <= r]


def put(cells, y1, y2, block):
    for x, z in cells:
        for y in range(y1, y2 + 1):
            d.set(x, y, z, block)


def bowl(cx, cz, y, radii, material="trim", band="accent"):
    """The underside of a round basin whose floor is layer y: one ring narrower on each layer, with a rounded lip."""
    for i, r in enumerate(radii):
        for x, z in disc(cx, cz, r):
            below = radii[i + 1] if i + 1 < len(radii) else -1
            off = math.hypot(x - cx, z - cz)
            if off > below and i and (x, z) != (cx, cz):
                d.set(x, y - i, z, stairs(material, opposite(towards(x - cx, z - cz)), top=True))
            else:
                d.set(x, y - i, z, band if i == 1 else material)


# ---------------------------------------------------------------------------- The rock is lined, floor below floor
d.box(0, 0, 9, 18, 0, 18, "grass")
FACE = 9
LEVELS = [(-6, 0, 18), (-12, 0, 18), (-18, 4, 18)]
for y, x1, x2 in LEVELS:
    d.box(x1, y, FACE, x2, y + 5, 17, "foundation")
    d.box(x1, y, FACE, x2, y + 5, FACE, "wall")
    d.box(x1 + 1, y + 1, FACE + 1, x2 - 1, y + 5, 16, "air")
    d.box(x1, y, FACE, x2, y, FACE, "trim")
d.box(0, 0, FACE, 18, 0, 17, "foundation")
belly(d, 4, 9, 18, 17, -19, 2, "trim", fill="foundation")
belly(d, 0, 9, 6, 17, -13, 5, "trim", fill="foundation")
d.box(5, -17, 10, 17, -13, 16, "air")
d.box(5, -18, 10, 17, -18, 16, "foundation")
d.box(4, -18, 9, 4, -12, 17, "wall")
d.box(1, -11, 10, 17, -7, 16, "air")
# Piers and bands on the face that nobody but the bridges can see
for x in (0, 9, 18):
    low = {0: -13, 9: -19, 18: -19}[x]
    d.box(x, low, 8, x, 1, 8, "trim")
    d.set(x, low - 1, 8, stairs("trim", "south", top=True))
    for y in (-6, -12):
        d.set(x, y, 7, stairs("trim", "south", top=True))
        d.box(x, y + 1, 7, x, y + 3, 7, "trim_wall")
        d.set(x, y + 4, 7, stairs("trim", "south"))
for y in (0, -6, -12, -18):
    for x in range(1, 18):
        if x != 9 and (y > -18 or x > 4):
            d.set(x, y, 8, stairs("trim", "south", top=True))

# ---------------------------------------------------------------------------- The round hall
put(disc(RX, RZ, 5.9), 0, 0, "paving")
put(disc(RX, RZ, 5.9, 4.9), 0, 0, "trim")
put(disc(RX, RZ, 5.95, 4.95), 1, 6, WHITE)
bowl(RX, RZ, -1, (5.6, 5.2, 4.2, 2.9, 1.6, .5), "trim", "wall")
put(disc(RX, RZ, 4), 0, 0, "prismarine_bricks")
put(disc(RX, RZ, 3.3), -1, 0, "air")
put(disc(RX, RZ, 3.3), -1, -1, lambda x, y, z: "light_blue_glazed_terracotta" if (x + z) % 2 else "light_blue_terracotta")
put(disc(RX, RZ, 2.3), -1, -1, "air")
put(disc(RX, RZ, 2.3), -2, -2, lambda x, y, z: "dark_prismarine" if math.hypot(x - RX, z - RZ) > 1.5 else "light_blue_concrete")
put(disc(RX, RZ, 1.5), -2, -2, "water")
put(disc(RX, RZ, 2.3), -3, -3, "light_blue_concrete")
d.set(RX, -2, RZ, "prismarine_wall")
for up, block in ((-1, "prismarine_wall"), (0, "sea_lantern"), (1, "prismarine_brick_slab")):
    d.set(RX, up, RZ, block)
for x, z, s in ((9, 11, "south"), (8, 11, "south"), (10, 11, "south")):
    d.set(x, 0, z, stairs("prismarine_brick", s))
    d.set(x, -1, z, "prismarine_bricks")
d.box(8, -1, 10, 10, -1, 10, stairs("prismarine_brick", "south"))
# Columns outside its wall, and tall arches towards the void
for k in range(16):
    a = math.pi / 8 * (k + .5)
    x, z = round(RX + math.cos(a) * 6.1), round(RZ + math.sin(a) * 6.1)
    if z <= 9:
        d.box(x, 1, z, x, 5, z, "trim_wall")
        d.set(x, 0, z, "trim")
        d.set(x, 6, z, "trim")
        d.set(x, 0 - 1, z, stairs("trim", opposite(towards(x - RX, z - RZ)), top=True))
for x, z in disc(RX, RZ, 5.95, 4.95):
    a = math.degrees(math.atan2(z - RZ, x - RX)) % 360
    if z <= 9 and not any(abs((a - m + 180) % 360 - 180) < 7.5 for m in (22, 158, 202, 246, 294, 338)):
        d.box(x, 1, z, x, 5, z, "air")
        d.set(x, 1, z, "light_blue_stained_glass_pane")
for x, z in ((9, 3), (8, 3), (10, 3)):
    d.clear(x, 1, z, x, 5, z)
    d.set(x, 1, z, "trim_wall")
for x, z in disc(RX, RZ, 7, 4.95):               # Cornice
    d.set(x, 7, z, "trim" if math.hypot(x - RX, z - RZ) <= 6 else stairs("trim", opposite(towards(x - RX, z - RZ)), top=True))
for x, z in disc(RX, RZ, 6.6, 5.4):
    d.set(x, 8, z, slab("roof"))
# The dome, and the eye at its top
d.dome(RX, 8, RZ, 5.3, "roof", height=5)
d.clear(RX - 1, 12, RZ - 1, RX + 1, 14, RZ + 1)
put(disc(RX, RZ, 2.3), 13, 13, "trim")
put(disc(RX, RZ, 1.5), 13, 13, "light_blue_stained_glass")
for x, z in ((7, 8), (11, 8), (9, 6), (9, 10)):
    d.box(x, 14, z, x, 15, z, "trim_wall")
put(disc(RX, RZ, 2.9), 16, 16, lambda x, y, z: stairs("roof", opposite(towards(x - RX, z - RZ))) if math.hypot(x - RX, z - RZ) > 1.5 else "roof")
put(disc(RX, RZ, 1), 17, 17, "roof")
spire(d, RX, 18, RZ, ("trim", "trim_wall", "end_rod[facing=up]"))
d.set(RX, 15, RZ, "lamp")
for x, z in ((5, 8), (13, 8), (9, 4)):
    d.set(x, 7, z, "lamp")

# ---------------------------------------------------------------------------- The front: a low hall between two turrets that open like flowers
d.walls(1, 1, 13, 17, 5, 17, "wall")
d.box(2, 1, 14, 16, 5, 16, "air")
d.clear(2, 1, 14, 16, 5, 16)
d.box(2, 0, 14, 16, 0, 16, "paving")
d.box(1, 6, 13, 17, 6, 17, lambda x, y, z: "flat_roof" if math.hypot(x - RX, z - RZ) > 5 else None)
for x in range(1, 18):
    d.set(x, 6, 18, stairs("roof", "north"))
    if x not in (1, 2, 16, 17) and not 6 <= x <= 12:
        d.set(x, 7, 17, "trim_wall")
for cx in (2, 16):
    d.box(cx - 1, 1, 15, cx + 1, 7, 17, "wall")
    for x, z in ((cx - 1, 17), (cx + 1, 17), (cx - 1, 15), (cx + 1, 15)):
        d.box(x, 1, z, x, 7, z, "trim")
    belly(d, max(0, cx - 2), 14, min(18, cx + 2), 18, 8, 1, "trim")
    d.box(cx - 1, 9, 15, cx + 1, 10, 17, "magenta_stained_glass")
    d.set(cx, 9, 16, "lamp")
    d.set(cx, 10, 16, "lamp")
    for x, z in ((cx - 1, 17), (cx + 1, 17), (cx - 1, 15), (cx + 1, 15)):
        d.box(x, 9, z, x, 10, z, "trim")
    hat(d, cx - 2, 14, cx + 2, 18, 11)
    spire(d, cx, 13, 16, ("roof", "trim_wall", "end_rod[facing=up]"))
    for y in (3,):
        slit(d, cx, y, 17, "south", 2)
# The entrance, a shell of three ribs
for r, z, block in ((3.6, 18, "trim"), (2.7, 17, "accent")):
    for x in range(5, 14):
        for y in range(1, 9):
            up = max(0, y - 4)
            off = math.hypot(x - 9, up)
            if off <= r + .4:
                d.set(x, y, z, block if off > r - .7 else None)
                if off <= r - .7:
                    d.clear(x, y, z, x, y, z)
d.box(6, 1, 18, 6, 4, 18, PILLAR)
d.box(12, 1, 18, 12, 4, 18, PILLAR)
for x in range(7, 12):
    for y in range(4, 8):
        if d.get(x, y, 17) is None:
            d.set(x, y, 17, "light_blue_stained_glass" if y > 4 else "trim")
d.set(9, 4, 17, "trim")
d.box(6, 0, 17, 12, 0, 18, "paving_2")
for x in (7, 11):
    d.box(x, 1, 17, x, 3, 17, "trim")
d.clear(8, 1, 17, 10, 3, 17)
d.clear(8, 1, 12, 10, 4, 14)
d.box(8, 0, 12, 10, 0, 13, "paving")
for x, s in ((8, "west"), (10, "east")):
    d.set(x, 5, 13, stairs("trim", s, top=True))
d.set(7, 1, 18, None)

# ---------------------------------------------------------------------------- Three bowls over nothing, each further down
def terrace(cx, cz, y, r, material="trim"):
    """A bowl whose rim is a seat, and the beams that hold it."""
    bowl(cx, cz, y, (r, r - .9, r - 1.8, r - 2.8, r - 3.8), material, "accent")
    for x, z in disc(cx, cz, r, r - 1):
        d.set(x, y, z, "accent")
        d.set(x, y + 1, z, "trim")
        d.set(x, y + 2, z, slab("trim"))
    for x in (cx - 2, cx + 2):
        strut(d, x, y - 7, FACE - 1, "north", 6)


def doorway(x, y, z, tall, wide=1):
    d.box(x - wide, y + 1, z, x + wide, y + tall, z, "air")
    for w in (-wide - 1, wide + 1):
        d.box(x + w, y + 1, z, x + w, y + tall + 1, z, "trim")
    d.box(x - wide, y + tall + 1, z, x + wide, y + tall + 1, z, "trim")
    for w, s in ((-wide, "west"), (wide, "east")):
        d.set(x + w, y + tall, z, stairs("trim", s, top=True))


terrace(4, 4, -6, 4.45)
terrace(14, 4, -12, 4.45)
# Sand, raked in rings around one stone
for x, z in disc(4, 4, 3.45):
    off = math.hypot(x - 4, z - 4)
    d.set(x, -6, z, "sand" if int(off + .5) % 2 else "white_concrete_powder")
    d.set(x, -7, z, "trim")
d.set(4, -6, 4, "polished_blackstone")
d.set(4, -5, 4, "polished_blackstone_wall")
d.set(4, -4, 4, "end_rod[facing=up]")
# Cushions
for x, z in disc(14, 4, 3.45):
    off = math.hypot(x - 14, z - 4)
    d.set(x, -12, z, ("magenta_wool", "purple_wool", "pink_wool", "purple_wool")[min(3, int(off + .5))])
    if off > 2.6:
        d.set(x, -11, z, ("purple_wool" if (x + z) % 3 else "magenta_wool") if z < 6 else None)
        if z < 6 and (x * 3 + z) % 4 == 0:
            d.set(x, -10, z, "white_carpet")
for x, z, colour in ((13, 4, "magenta"), (15, 3, "black"), (14, 6, "white"), (12, 5, "purple")):
    d.set(x, -11, z, colour + "_carpet")
for x, z in disc(14, 4, 4.45, 3.45):              # A screen of glass around them, higher than the sand had
    if z < 8:
        d.set(x, -10, z, "trim" if (x - 14) % 4 == 0 and (z % 4 == 0) or abs(x - 14) == 3 and abs(z - 4) == 3 else "purple_stained_glass_pane")
        d.set(x, -9, z, slab("roof") if d.get(x, -10, z) != "trim" else "trim")

# The last one is closed
bowl(9, 4, -18, (4.45, 4.2, 2.6), "trim", "accent")
put(disc(9, 4, 4.45), -18, -18, "wall")
d.dome(9, -16, 4, 4.3, "roof", height=3)
put(disc(9, 4, 4.6, 3.4), -17, -16, lambda x, y, z: "wall")
put(disc(9, 4, 3.45), -17, -16, "air")
for k in range(8):
    a = math.pi / 4 * k + math.pi / 8
    x, z = round(9 + math.cos(a) * 4.2), round(4 + math.sin(a) * 4.2)
    d.box(x, -17, z, x, -15, z, "trim")
for x, z in ((9, 0), (5, 4), (13, 4)):
    d.box(x, -16, z, x, -15, z, "tinted_glass")
put(disc(9, 4, 3.45), -18, -18, "black_wool")
put(disc(9, 4, 2.3), -18, -18, "purple_concrete")
put(disc(9, 4, 1.2), -18, -18, "black_concrete")
d.box(9, -13, 4, 9, -12, 4, "roof")
d.set(9, -18, 4, "obsidian")
d.set(9, -17, 4, "end_rod[facing=up]")
for x, z in ((7, 2), (11, 2), (7, 6), (11, 6)):    # Two blocks high, each with its back to the middle
    d.set(x, -17, z, "black_wool")
    d.set(x, -16, z, "black_carpet")
d.box(8, -17, 8, 10, -14, 8, "wall")
d.box(7, -17, 8, 7, -13, 8, "trim")
d.box(11, -17, 8, 11, -13, 8, "trim")
d.box(8, -13, 7, 10, -13, 8, "trim")

# ---------------------------------------------------------------------------- Ways down, through the changing rooms
def way_down(x, y, z, facing, rise, width, material, under):
    """Like flight, but what it opens up below the street is air instead of rock."""
    before = set(d.blocks)
    d.flight(x, y, z, facing, rise, width, material, under)
    for x, y, z in before - set(d.blocks):
        if y <= 0:
            d.set(x, y, z, "air")


way_down(16, -5, 16, "west", 6, 2, "wood", "wood")
way_down(2, -11, 15, "east", 6, 2, "wood", "wood")
way_down(16, -17, 16, "west", 6, 2, "wood", "wood")
doorway(4, -6, 9, 3)
doorway(14, -12, 9, 3)
doorway(9, -18, 9, 4, 0)
d.box(9, -17, 7, 9, -14, 8, "air")
for cx, y in ((4, -6), (14, -12)):
    for x in (cx - 1, cx, cx + 1):
        for z in (7, 8):
            d.box(x, y + 1, z, x, y + 3, z, "air")
            d.set(x, y, z, "trim")


def mirror(x, y, z, side, tall, state):
    """A mirror in its frame on a wall behind x, y, z: open, or under its cloth."""
    bx, bz = step(x, z, opposite(side))
    d.box(bx, y, bz, bx, y + tall - 1, bz, "white_concrete")
    if state == "open":
        d.box(x, y, z, x, y + tall - 1, z, "light_blue_stained_glass_pane")
    else:
        d.box(x, y, z, x, y + tall - 1, z, "light_blue_stained_glass_pane" if state == "half" else state)
        if state == "half":
            d.set(x, y + tall - 1, z, "gray_wool")


def hooks(x1, x2, y, z, side, high, robes, every=2):
    """A row of hooks on the wall behind, `high` above the floor, with something on some of them."""
    for n, x in enumerate(range(x1, x2 + 1, every)):
        robe = robes[n % len(robes)]
        d.set(x, y + high, z, f"{robe}_wall_banner[facing={side}]" if robe else f"tripwire_hook[facing={side}]")


# First: at the height of a hand, with a low bench and a mirror to look into
d.box(3, 1, 14, 6, 1, 14, slab("birch"))
hooks(3, 6, 0, 14, "south", 2, (None, "white", None, "light_blue"), 1)
mirror(4, 1, 16, "north", 3, "open")
d.box(3, 1, 16, 3, 3, 16, WHITE)
d.box(5, 1, 16, 5, 3, 16, WHITE)
d.set(4, 4, 16, WHITE)
d.set(6, 1, 16, "decorated_pot")
d.box(5, 1, 15, 6, 1, 15, "light_blue_carpet")
d.set(12, 1, 14, "barrel[facing=south]")
d.set(13, 1, 14, "light_blue_shulker_box")
d.set(14, 1, 14, "white_shulker_box")
d.loot(7, 1, 16, "home", "north")
d.set(12, 2, 14, "white_wool")
d.set(12, 3, 14, "light_blue_carpet")
for at in ((6, 5, 15), (12, 5, 15)):
    d.set(*at, "lamp")
# Second: higher hooks, and the mirror half hidden
d.box(2, -6, 10, 16, -6, 14, "floor")
d.box(13, -5, 10, 16, -5, 10, slab("wood", top=True))
hooks(13, 16, -6, 10, "south", 3, ("magenta", None, "purple", None), 1)
mirror(17, -5, 12, "west", 3, "half")
d.box(17, -5, 11, 17, -2, 11, "wood")
d.box(17, -5, 13, 17, -2, 13, "wood")
d.set(17, -2, 12, "wood")
d.set(1, -5, 10, "wood_fence")                    # A rake, leaning in the corner
d.set(1, -4, 10, "wood_fence")
d.set(1, -3, 10, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(2, -5, 10, "barrel[facing=up]")
d.set(2, -4, 10, "sand")
d.loot(1, -5, 13, "home", "east")
d.box(12, -5, 12, 14, -5, 13, "magenta_carpet")
for at in ((5, -1, 12), (12, -1, 12)):
    d.set(*at, "lamp")
# Third: a bench as high as our chests, hooks at four, and a cloth over the mirror
d.box(2, -12, 10, 17, -12, 14, "floor")
d.box(5, -11, 10, 10, -11, 10, "wood_fence")
d.box(5, -10, 10, 10, -10, 10, slab("wood"))
hooks(5, 10, -12, 10, "south", 4, ("purple", None, "black", None), 1)
mirror(1, -11, 12, "east", 4, "black_wool")
d.box(1, -11, 11, 1, -7, 11, "wood")
d.box(1, -11, 13, 1, -7, 13, "wood")
d.set(1, -7, 12, "wood")
d.set(17, -11, 13, "purple_shulker_box")
d.set(17, -11, 12, "magenta_shulker_box")
d.set(17, -10, 13, "black_shulker_box")
d.loot(17, -11, 11, "hall", "west")
d.box(4, -11, 12, 9, -11, 13, "purple_carpet")
for at in ((4, -7, 12), (13, -7, 12)):
    d.set(*at, "lamp")
# Fourth: hooks that we cannot reach at all
d.box(5, -18, 10, 17, -18, 14, "purple_concrete")
d.box(5, -18, 10, 17, -18, 10, "black_concrete")
hooks(11, 16, -18, 10, "south", 5, ("black", None, None), 1)
d.box(12, -17, 10, 15, -16, 10, "black_wool")
d.box(12, -15, 10, 15, -15, 10, "black_carpet")
d.box(5, -17, 13, 5, -13, 13, "black_wool")
d.box(5, -17, 11, 5, -13, 11, "black_wool")
d.box(5, -13, 12, 5, -13, 12, "black_wool")
d.loot(5, -17, 15, "vault", "east")
d.box(5, -17, 14, 6, -14, 14, "wood")
d.set(6, -17, 16, "ender_chest[facing=north]")
d.set(5, -17, 16, "sand")
d.set(5, -16, 16, "glass")
d.set(17, -17, 12, "black_shulker_box")
d.life(12, -17, 13, "shulker")
d.set(11, -13, 13, "lamp")
d.box(8, -17, 11, 10, -17, 14, "black_carpet")
# A carved head for guests, by the front door
d.set(13, 1, 18, "trim")
d.set(13, 2, 18, "trim_wall")
d.set(13, 3, 18, "carved_pumpkin[facing=south]")
d.save()
