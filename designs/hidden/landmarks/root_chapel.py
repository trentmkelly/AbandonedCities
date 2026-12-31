"""Somebody planted six saplings in a ring, bent them together year after year, and sat down in the middle to play.

  Roots    six of them, which rise, lean in and wind around each other into one trunk; coloured glass where they leave gaps
  Inside   one seat, a half circle of tuned note blocks, copper pipes behind them, bells and lamps on chains
  Below    a round cellar of sounding pots and still water, so that every note comes back: down a cleft at the back
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "..")]
from kit import Design, SIDES, slab, stairs
from warm import *

S, C = 11, 5
d = Design("root_chapel", "Root chapel", type="garden", size=S, world="hidden")
CELLS = [(x, z) for x in range(S) for z in range(S)]
far = lambda x, z: math.hypot(x - C, z - C)
turn = lambda x, z: math.degrees(math.atan2(C - x, z - C)) % 360      # 0 is south, and on through west, north and east
BARK = "wood_log[axis=y]"
LEAVES = "wood_leaves[persistent=true]"

PROFILE = [(1, 4.5), (2, 4.45), (3, 4.4), (4, 4.2), (5, 3.8), (6, 3.1), (7, 2.3), (8, 1.4), (9, 1.0), (10, .9), (11, 1.2)]
WIDE = dict(PROFILE)

# ---------------------------------------------------------------------------- Ground
for x, z in CELLS:
    r = far(x, z)
    d.set(x, 0, z, "paving" if r <= 3.6 and (x * 3 + z * 5) % 4 or abs(x - C) <= 1 and z > 8 else "grass")

# ---------------------------------------------------------------------------- Between the roots: glass below, a mesh of thinner roots above
GLASS = ["yellow", "orange", "red", "orange", "yellow", "white"]
for x, z in CELLS:
    r, t = far(x, z), turn(x, z)
    for y in range(1, 9):
        wide = WIDE[y]
        if not wide - .75 < r <= wide + (.35 if y < 6 else .5):
            continue
        gap = int(((t + 30) % 360) // 60)                            # 0 is the door
        off = abs((t + 30) % 60 - 30)                                # From the middle of the gap
        if gap == 0 and y <= 3 and abs(x - C) <= 1:
            continue
        if y == 1:
            block = "muddy_mangrove_roots" if off > 9 else "moss_block"
        elif y <= 4 and gap != 3:
            block = GLASS[(gap + y) % 5] + "_stained_glass"
        else:
            block = "mangrove_roots" if (x + y + z) % 3 else "moss_block"
        d.set(x, y, z, block)

# ---------------------------------------------------------------------------- The six roots
def along(k, y):
    """The middle of root k at this height."""
    t = math.radians(30 + 60 * k + max(0, y - 3.5) * 17)
    y0 = min(int(y), 10)
    wide = WIDE[y0] + (WIDE[y0 + 1] - WIDE[y0]) * (y - y0)
    return C - wide * math.sin(t), C + wide * math.cos(t)


for k in range(6):
    for i in range(0, 81):
        y = 1 + i / 8
        a, b = along(k, y)
        thick = .95 if y < 1.6 else .62 if y < 7 else .55
        for x, z in CELLS:
            if math.hypot(x - a, z - b) <= thick and x not in (0, 10) and not (abs(x - C) <= 1 and z > 7 and y < 4):
                d.set(x, int(y + .5) if y > 1.5 else 1, z, BARK)
d.box(4, 9, 4, 6, 11, 6, lambda x, y, z: BARK if far(x, z) <= 1.2 or y == 9 else d.get(x, y, z))

# ---------------------------------------------------------------------------- Crown
for cx, cy, cz, wide, tall in ((5, 13, 5, 4.2, 2.4), (2.6, 11.6, 4, 2.7, 1.6), (7.6, 11.8, 6.6, 2.7, 1.7), (6.4, 12, 2.6, 2.4, 1.5), (3.8, 12, 7.8, 2.2, 1.4), (5.4, 15, 4.8, 2.4, 1.5)):
    for x, z in CELLS:
        for y in range(10, 18):
            if math.hypot(x - cx, z - cz) ** 2 / wide ** 2 + (y - cy) ** 2 / tall ** 2 <= 1 and d.get(x, y, z) is None:
                d.set(x, y, z, "flowering_azalea_leaves[persistent=true]" if (x * 7 + y * 3 + z * 5) % 9 == 0 else LEAVES)
for x, z, axis in ((3, 5, "x"), (7, 5, "x"), (5, 3, "z"), (6, 7, "z")):
    d.set(x, 11, z, f"wood_log[axis={axis}]")

# ---------------------------------------------------------------------------- Inside: the seat, and everything within reach of it
d.set(5, 1, 6, stairs("mangrove", "south"))
TUNED = [(3, 5, "flute", "clay", 6), (3, 4, "guitar", "white_wool", 8), (4, 3, "banjo", "hay_block", 11), (5, 3, "harp", "grass", 13),
         (6, 3, "didgeridoo", "pumpkin", 15), (7, 4, "xylophone", "calcite", 18), (7, 5, "bass", "mangrove_planks", 20)]
for x, z, sound, below, note in TUNED:
    d.set(x, 1, z, f"note_block[instrument={sound},note={note}]")
    d.set(x, 0, z, below)
for (x, z), tall in {(2, 5): 1, (2, 4): 2, (3, 3): 3, (4, 2): 4, (5, 2): 4, (6, 2): 4, (7, 3): 3, (8, 4): 2, (8, 5): 1}.items():
    d.set(x, 1, z, "waxed_cut_copper")
    for y in range(2, 2 + tall):
        d.set(x, y, z, "waxed_lightning_rod[facing=up]")
def hang(x, z, y, thing):
    """Something on a chain that reaches up to whatever is there."""
    d.set(x, y, z, thing)
    for up in range(y + 1, 11):
        if d.get(x, up, z) is not None:
            break
        d.set(x, up, z, "iron_chain[axis=y]")


hang(5, 5, 6, BULB)
hang(4, 4, 5, "bell[attachment=ceiling,facing=north]")
hang(6, 4, 5, "bell[attachment=ceiling,facing=north]")
hang(3, 6, 4, HANGING)
hang(7, 6, 4, HANGING)
for x, z in ((5, 5), (4, 5), (6, 5), (5, 4), (4, 4), (6, 4)):          # The music goes down here
    d.set(x, 0, z, "waxed_copper_grate")
d.set(3, 1, 7, "mangrove_slab[type=top]")
d.set(3, 2, 7, CANDLES)
d.loot(2, 1, 6, "workshop", "east")
d.loot(8, 1, 6, "temple", "west")
d.life(7, 1, 7, "copper_golem")

# ---------------------------------------------------------------------------- Below
LOW = -4
for x, z in CELLS:
    r = far(x, z)
    if r <= 4.3:
        d.set(x, LOW, z, "water" if r <= 1.5 else "mud_bricks" if r <= 3.3 else "packed_mud")
        d.set(x, LOW - 1, z, "packed_mud")
        for y in range(LOW + 1, 0):
            if r <= 3.3:
                d.dig(x, y, z, x, y, z)
            else:
                d.set(x, y, z, "muddy_mangrove_roots" if (x * 2 + y + z) % 3 else "packed_mud")
    if 1.5 < r <= 3.3 and d.get(x, 0, z) == "grass":
        d.set(x, 0, z, "rooted_dirt")
for x, z in ((2, 5), (3, 3), (7, 3), (8, 5), (7, 7), (3, 7)):
    d.set(x, LOW + 1, z, "decorated_pot[facing=%s]" % ("east" if x < C else "west"))
for x, z in ((2, 4), (2, 6), (8, 4), (8, 6), (4, 8), (6, 8)):
    d.set(x, LOW + 1, z, BARK)
    d.set(x, LOW + 2, z, "decorated_pot[facing=%s]" % ("east" if x < C else "west"))
    d.set(x, -1, z, "hanging_roots") if x in (4, 6) else None
for x, z in ((3, 6), (7, 6), (3, 4), (7, 4), (5, 7)):
    d.set(x, -1, z, "hanging_roots")
d.loot(5, LOW + 1, 8, "vault", "north")
d.set(5, -1, 8, FROG)
d.set(4, -1, 5, "iron_chain[axis=y]")
d.set(4, -2, 5, HANGING)
# The cleft at the back
for y in range(LOW + 1, 3):
    d.set(5, y, 1, "ladder[facing=south]") if y < 1 else d.clear(5, y, 1, 5, y, 1)
    d.set(5, y, 0, "packed_mud") if y < 0 else None
d.clear(5, 1, 0, 5, 2, 0)
d.dig(5, LOW + 1, 2, 5, LOW + 2, 2)
for x in (4, 6):
    d.set(x, 1, 0, "azalea" if x == 6 else "fern")
d.set(6, 2, 0, LEAVES)
d.set(6, 3, 0, LEAVES)
d.set(5, 3, 0, "moss_block")
d.set(5, 2, 0, "hanging_roots")
for x, z in CELLS:                                                   # What grows around it
    if d.get(x, 0, z) == "grass" and d.get(x, 1, z) is None and far(x, z) > 4.6 and z != 0 and (x, z) not in ((0, 5), (10, 5), (0, 4), (10, 4), (0, 6), (10, 6)) and (x * 5 + z * 3) % 7 < 4:
        d.set(x, 1, z, ("fern", "red_mushroom", "short_grass", "flowering_azalea", "fern", "brown_mushroom")[(x + 2 * z) % 6])
for x, z in ((1, 4), (9, 7), (2, 7), (8, 2), (4, 9), (6, 9)):
    top = next((y for y in range(12, 6, -1) if d.get(x, y, z) is None and d.get(x, y + 1, z) is not None), None)
    if top:
        d.set(x, top + 1, z, "moss_block")
        vines(d, x, top, z, 3)
for (x, y, z), block in list(d.blocks.items()):                      # Moss on the roots, and no cut ends to be seen from inside
    if block == BARK and y > 0:
        if d.get(x, y - 1, z) is None and y > 1:
            for axis, a, b in (("x", 1, 0), ("z", 0, 1)):
                if all((d.get(x + i * a, y, z + i * b) or "").startswith(("wood_log", "moss_block")) for i in (1, -1)):
                    d.set(x, y, z, f"wood_log[axis={axis}]")
                    break
            else:
                if 5 <= y < 10:
                    d.set(x, y, z, "mangrove_roots")
        if d.get(x, y + 1, z) is None:
            d.set(x, y + 1, z, "moss_carpet")
d.save()
