"""The carrier that took rockets to the pad, left standing halfway: four double tracks, an engine room on them, a flat deck on top.

  Layers 1-5   the tracks; between them one can walk through underneath. A hammock hangs there, and a ladder leads up through the belly
  Layer  8     the engine room: two engines, two generators, a cross of gangways
  Layer  12    the deck with four cradles for the launch table, and two cabs, one for each way it can go
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Design, log, slab, stairs
from launch_kit import BARS, BLACK, GREY, LAMP, ORANGE, PALE, QUARTZ, STEEL, WHITE, Pen, button, chain, lever

d = Design("launch_crawler", "Rocket carrier", size=37, world="site")
pen = Pen(d)
rnd = d.random
FLOOR, DECK = 8, 12

# ---- The road: two lanes of stones, pressed flat behind it, and a strip of grass between them
d.box(0, 0, 0, 36, 0, 36, "grass")
for z in range(37):
    for x in range(37):
        lane = 1 <= x <= 11 or 25 <= x <= 35
        if lane:
            belt = (x - 1) % 24 not in (0, 4, 5, 6, 10)
            d.set(x, 0, z, ("cobbles" if z % 2 else "paving_2") if belt and z > 8 else "gravel" if rnd.random() < 0.35 else "cobbles")
        elif 12 <= x <= 24 and rnd.random() < 0.06:
            d.set(x, 1, z, rnd.choice(["short_grass", "short_grass", "dandelion", "fern"]))
d.clear(16, 1, 0, 20, 1, 36)
d.box(17, 0, 0, 19, 0, 36, lambda x, y, z: "paving" if z % 3 else "paving_2")

# ---- Tracks
LONG = 11


def belt(x, z0):
    """A chain of shoes, three wide, round a row of wheels."""
    shoe = lambda n: "polished_blackstone" if n % 2 else "polished_deepslate"
    step = lambda k, top: stairs("polished_deepslate", "south" if k < 5 else "north", top=top)
    for w in range(3):
        side = w in (0, 2)
        for k in range(LONG):
            z = z0 + k
            if k in (0, LONG - 1):                                # Round at both ends
                d.set(x + w, 2, z, step(k, True))
                d.set(x + w, 3, z, shoe(0))
                d.set(x + w, 4, z, step(k, False))
                continue
            near = k in (1, LONG - 2)
            d.set(x + w, 1, z, step(k, True) if near else shoe(k))
            d.set(x + w, 5, z, step(k, False) if near else shoe(k))
            for y in (2, 3, 4):
                wheel = k in (1, 2, 3) or k in (7, 8, 9)
                hub = y == 3 and k in (2, 8)
                d.set(x + w, y, z, ORANGE if hub and side or y == 3 and not wheel else PALE if wheel and (y == 3 or k in (2, 8)) else STEEL if wheel or k % 2 else GREY)


for x0 in (2, 26):
    for z0 in (3, 22):
        belt(x0, z0)
        belt(x0 + 6, z0)
        mid = z0 + LONG // 2
        d.box(x0 + 3, 2, mid - 3, x0 + 5, 5, mid + 3, ORANGE)     # The truck between them, and the jacks that keep the deck level
        d.box(x0 + 3, 2, mid - 3, x0 + 5, 2, mid + 3, GREY)
        d.box(x0 + 3, 6, mid - 1, x0 + 5, 7, mid + 1, WHITE)
        for z in (mid - 3, mid + 3):
            d.box(x0 + 4, 6, z, x0 + 4, 7, z, "waxed_copper_block")
        d.box(x0 + 1, 6, mid, x0 + 7, 6, mid, GREY)
        d.set(x0 + 4, 4, mid + 3 if z0 > 10 else mid - 3, LAMP)
        for z in (mid - 1, mid + 1):
            d.set(x0 + 4, 3, mid + (4 if z > mid else -4), stairs("polished_deepslate", "north" if z > mid else "south", top=True))

# ---- The body
d.box(4, FLOOR, 5, 32, FLOOR, 31, STEEL)
d.box(5, FLOOR, 6, 31, FLOOR, 30, PALE)
d.walls(4, FLOOR + 1, 5, 32, DECK - 1, 31, lambda x, y, z: ORANGE if y == FLOOR + 1 else WHITE)
d.box(3, DECK, 4, 33, DECK, 32, STEEL)
d.walls(3, DECK, 4, 33, DECK, 32, ORANGE)
for x in range(4, 33, 4):                                         # Brackets under the rim
    for z, side in ((4, "south"), (32, "north")):
        d.set(x, DECK - 1, z, stairs("polished_andesite", side, top=True))
for z in range(5, 32, 4):
    for x, side in ((3, "east"), (33, "west")):
        d.set(x, DECK - 1, z, stairs("polished_andesite", side, top=True))
for x in (8, 12, 24, 28):                                         # Round windows in the long sides, louvres in the others
    for z in (5, 31):
        d.set(x, FLOOR + 2, z, "glass")
for z in range(9, 28, 6):
    for x in (4, 32):
        d.box(x, FLOOR + 2, z, x, FLOOR + 2, z + 2, BARS)
for x in (9, 18, 27):                                             # Girders below
    d.box(x, FLOOR - 1, 5, x, FLOOR - 1, 31, GREY)
for z in (12, 24):
    d.box(4, FLOOR - 1, z, 32, FLOOR - 1, z, GREY)
for x, z in ((14, 9), (22, 9), (14, 27), (22, 27), (14, 18), (22, 18)):
    d.set(x, FLOOR - 1, z, LAMP)
for side, z in (("north", 5), ("south", 31)):                     # Headlights and the sign
    put = pen.face(side, z)
    for x in (6, 7, 29, 30):
        put(x, FLOOR + 1, 0, LAMP)

for plane, side in ((4, "west"), (32, "east")):                   # The sign on a board over the edge, on both long sides
    put = pen.face(side, plane)
    pen.sign(put, 15, FLOOR - 1, 7, 9, out=2, panel=WHITE, margin=0)
    for z in (16, 20):
        for y in (FLOOR + 1, DECK):
            put(z, y, 1, GREY)

# ---- The engine room
WARM = "waxed_copper_block"
for x0 in (7, 23):                                                # An engine on each side, as long as a bus
    d.box(x0, FLOOR + 1, 9, x0 + 6, FLOOR + 1, 18, GREY)
    d.box(x0 + 1, FLOOR + 2, 9, x0 + 5, FLOOR + 2, 18, lambda x, y, z: ORANGE)
    d.box(x0 + 2, FLOOR + 3, 9, x0 + 4, FLOOR + 3, 18, lambda x, y, z: WARM if z % 2 else STEEL)
    for z in range(10, 18, 2):
        d.set(x0 + 1, FLOOR + 3, z, slab("polished_andesite"))
        d.set(x0 + 5, FLOOR + 3, z, slab("polished_andesite"))
        d.set(x0 if x0 > 18 else x0 + 6, FLOOR + 2, z, lever("west" if x0 > 18 else "east", "wall") if z == 12 else button("west" if x0 > 18 else "east", "wall"))
    d.box(x0 + 2, FLOOR + 1, 21, x0 + 4, FLOOR + 3, 26, lambda x, y, z: BLACK if z in (21, 26) else WHITE if y == FLOOR + 2 else ORANGE)
    d.box(x0 + 3, FLOOR + 2, 19, x0 + 3, FLOOR + 2, 20, log("quartz_pillar", "z"))
for x in (16, 20):                                                # The gangway in the middle, higher than the cables beside it
    for z in range(6, 31):
        if z not in (18, 19, 20):
            if 8 < z < 27:
                d.set(x, FLOOR + 1, z, BARS)
for z in range(8, 30, 5):
    d.set(18, DECK - 1, z, LAMP)
    d.set(10, DECK - 1, z, LAMP)
    d.set(26, DECK - 1, z, LAMP)
d.box(5, FLOOR + 1, 7, 5, FLOOR + 2, 8, "barrel[facing=east]")    # Bench, lockers, a game on a barrel
d.box(6, FLOOR + 1, 29, 10, FLOOR + 1, 30, "air")
d.box(6, FLOOR + 1, 30, 10, FLOOR + 1, 30, lambda x, y, z: ["smithing_table", "spruce_planks"][x % 2])
d.set(7, FLOOR + 2, 30, "flower_pot")
d.set(9, FLOOR + 2, 30, "anvil[facing=east]")
d.set(25, FLOOR + 1, 29, "barrel[facing=up]")
d.set(25, FLOOR + 2, 29, "orange_carpet")
pen.chair(24, FLOOR + 1, 29, "east", "spruce")
pen.chair(26, FLOOR + 1, 29, "west", "spruce")
for x in (29, 30, 31):
    d.box(x, FLOOR + 1, 6, x, FLOOR + 2, 6, [PALE, ORANGE][x % 2])
d.set(28, FLOOR + 1, 6, slab("birch"))
for x in range(12, 16):                                           # Switchboard
    d.box(x, FLOOR + 1, 6, x, FLOOR + 3, 6, PALE)
    d.set(x, FLOOR + 2, 6, [LAMP, "observer[facing=south]", BLACK, LAMP][x % 4])
    d.set(x, FLOOR + 1, 7, "air")
d.set(13, FLOOR + 3, 7, lever("south", "wall"))
d.loot(31, FLOOR + 1, 30, "tools", "west")
d.loot(5, FLOOR + 1, 30, "warehouse", "east")
d.box(18, 1, 20, 18, FLOOR, 20, "ladder[facing=north]")           # Up through the belly
d.box(18, 1, 21, 18, FLOOR - 1, 21, GREY)
d.set(18, FLOOR + 1, 21, "air")
for x, z in ((17, 20), (19, 20), (18, 21)):
    d.set(x, FLOOR + 1, z, BARS)
d.set(17, 0, 20, "paving_2")

# ---- Stairs on the south side, first to the engine room, then to the deck
pen.flight(9, 1, 34, "east", 8, width=2)
d.box(17, FLOOR, 32, 21, FLOOR, 35, STEEL)
for x in range(9, 17):                                            # Only the steps, no wall under them
    for y in range(1, x - 8):
        for z in (34, 35):
            if y < x - 9:
                d.blocks.pop((x, y, z), None)
for x in (13, 17, 21):
    d.box(x, 1, 35, x, FLOOR - 1, 35, GREY)
pen.flight(21, FLOOR + 1, 34, "east", 4, width=2)
d.box(25, DECK, 33, 26, DECK, 35, STEEL)
d.box(26, 1, 35, 26, DECK - 1, 35, GREY)
d.clear(18, FLOOR + 1, 31, 19, FLOOR + 2, 31)
d.clear(18, FLOOR + 1, 32, 19, FLOOR + 3, 32)
d.set(20, FLOOR + 3, 32, LAMP)
d.door(18, FLOOR + 1, 31, "north", "iron", "left", open=True)
d.door(19, FLOOR + 1, 31, "north", "iron", "right", open=True)
d.box(17, FLOOR + 1, 33, 17, FLOOR + 1, 33, BARS)
pen.rail(17, FLOOR + 1, 35, 20, 35)

# ---- The deck
for x in range(3, 34):
    for z in range(4, 33):
        edge = x in (3, 33) or z in (4, 32)
        if edge and not (25 <= x <= 26 and z == 32) and not (x == 18 and z == 4):
            d.set(x, DECK + 1, z, BARS)
        elif not edge and (x in (6, 30) or z in (7, 29)):
            d.set(x, DECK, z, ORANGE if (x + z) // 2 % 2 else BLACK)
d.box(14, DECK, 14, 22, DECK, 22, PALE)
pen.disc(18, DECK, 18, 4.3, DECK, ORANGE, inner=3.3)
pen.rail(27, DECK + 1, 33, 27, 35)
for x in (8, 28):                                                 # Cradles for the launch table
    for z in (11, 25):
        d.box(x - 1, DECK + 1, z - 1, x + 1, DECK + 1, z + 1, ORANGE)
        d.box(x, DECK + 2, z, x, DECK + 3, z, WARM)
        d.box(x - 1, DECK + 4, z - 1, x + 1, DECK + 4, z + 1, slab("polished_deepslate"))
d.box(18, 1, 3, 18, DECK, 3, "ladder[facing=north]")              # A ladder in the north
d.box(18, 2, 4, 18, DECK - 1, 4, GREY)
d.set(18, DECK, 3, "ladder[facing=north]")


def cab(x, z, out):
    """Five by five, all glass, leaning over the edge in the direction it drives."""
    y = DECK
    d.box(x, y, z, x + 4, y, z + 4, WHITE)
    d.box(x, y + 1, z, x + 4, y + 3, z + 4, "air")
    d.walls(x, y + 1, z, x + 4, y + 3, z + 4, "glass")
    d.walls(x, y + 1, z, x + 4, y + 1, z + 4, ORANGE)
    for a in (x, x + 4):
        for b in (z, z + 4):
            d.box(a, y + 1, b, a, y + 3, b, WHITE)
    d.box(x - 1, y + 4, z - 1, x + 5, y + 4, z + 5, slab(QUARTZ))
    d.box(x, y + 4, z, x + 4, y + 4, z + 4, WHITE)
    d.set(x + 2, y + 4, z + 2, LAMP)
    front, step = (z, 1) if out == "north" else (z + 4, -1)
    back = z + 4 if out == "north" else z
    d.box(x + 1, y + 1, front + step, x + 3, y + 1, front + step, GREY)
    for i, thing in enumerate((lever(out), "white_carpet", button(out))):
        d.set(x + 1 + i, y + 2, front + step, thing)
    d.set(x + 2, y + 1, front + 2 * step, stairs("waxed_cut_copper", "south" if out == "north" else "north"))
    d.clear(x + 2, y + 1, back, x + 2, y + 2, back)
    d.door(x + 2, y + 1, back, out, "birch", open=out == "south")
    for a in (x, x + 4):
        d.set(a, y + 5, front, LAMP)
    d.set(x + 2, y + 5, z + 2, "lightning_rod[facing=up]")


cab(5, 2, "north")
cab(28, 30, "south")
d.set(29, DECK + 1, 33, "potted_cactus")
d.set(8, DECK + 1, 5, "flower_pot")
for a in (5, 6, 7, 8, 9):                                         # Brackets that carry the overhang
    d.set(a, DECK - 1, 4, stairs("polished_andesite", "south", top=True))
    d.set(a, DECK - 1, 3, slab("polished_andesite", top=True))
for a in (28, 29, 30, 31, 32):
    d.set(a, DECK - 1, 32, stairs("polished_andesite", "north", top=True))
    d.set(a, DECK - 1, 33, slab("polished_andesite", top=True))
for x, z in ((12, 9), (24, 27)):                                  # Exhausts
    d.box(x, DECK + 1, z, x + 1, DECK + 3, z, GREY)
    d.box(x, DECK + 4, z, x + 1, DECK + 4, z, "polished_deepslate")
    d.set(x, DECK + 5, z, slab("polished_deepslate"))
for x, z in ((3, 32), (33, 4)):                                   # Lamps on poles
    d.box(x, DECK + 1, z, x, DECK + 3, z, "andesite_wall")
    d.set(x, DECK + 4, z, LAMP)
# Lunch on the move: a crate for a table, four seats, one cup; they never cleared it away
d.box(17, DECK + 1, 18, 18, DECK + 1, 18, "barrel[facing=up]")
d.set(17, DECK + 2, 18, "cake[bites=4]")
d.set(18, DECK + 2, 18, "flower_pot")
pen.chair(17, DECK + 1, 17, "south", "spruce")
pen.chair(18, DECK + 1, 19, "north", "spruce")
pen.chair(19, DECK + 1, 18, "west", "spruce")
d.set(16, DECK + 1, 20, "orange_wool")
pen.crates(12, DECK + 1, 26, 2)
pen.crates(23, DECK + 1, 8, 1)
d.loot(13, DECK + 1, 28, "tools", "north")
d.box(20, DECK + 1, 26, 21, DECK + 1, 26, chain("x"))
d.set(22, DECK + 1, 26, "iron_chain[axis=x]")

# ---- Below: the hammock between two tracks, a crate beside it
d.set(9, 3, 14, chain("z"))
d.set(9, 3, 21, chain("z"))
for z in (15, 20):
    d.set(9, 3, z, "birch_trapdoor[facing=north,half=bottom,open=false]")
for z in (16, 17, 18, 19):
    d.set(9, 2, z, "orange_wool" if z == 16 else "birch_trapdoor[facing=north,half=top,open=false]")
d.set(11, 1, 17, "barrel[facing=up]")
d.set(11, 2, 17, "white_candle[candles=1,lit=false]")
d.set(11, 1, 18, "bookshelf")
d.loot(11, 1, 15, "home", "east")
d.set(7, 1, 17, "flower_pot")
# Chocks, so that it does not roll away; a can of oil; a spade
for x in (3, 9, 27, 33):
    d.set(x, 1, 2, stairs("spruce", "south"))
d.set(23, 1, 30, "cauldron")
d.set(22, 1, 31, "yellow_terracotta")
d.mark(18, 1, 0, "road", "north")
d.save()
