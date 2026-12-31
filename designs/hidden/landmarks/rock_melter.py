"""The garage of the machine that melted the caverns out of the rock.

  West    a knoll with the last tunnel in it, smooth as glass, which stops after a few blocks. Steps lead up to where the crew had lunch
  Middle  the machine, its nose still in the hole; go in and sit down. On its flank a sign was chiselled off
  Below   the pit, with trays under every leak, and a sheet that hangs a little too straight
  North   the bench, the spare glass, the boots, under the half of the roof that was ever finished
"""
from workly import *
from sculpt import carve, np

S = 19
d = Design("rock_melter", "Rock melter", type="work", size=S, world="hidden")
COPPER, GLASS = "waxed_cut_copper", "black_stained_glass"
MY, MZ = 4.8, 8.5                                                    # The axis of machine and tunnel

# ---------------------------------------------------------------------------- The knoll


def knoll(x, y, z):
    wobble = .10 * np.sin(1.1 * x + .9 * z) + .08 * np.sin(1.7 * y - .8 * z)
    return np.maximum(np.sqrt(((x - 2.9) / 4.3) ** 2 + (y / 11.9) ** 2 + ((z - 8.5) / 8.0) ** 2) - 1 + wobble * .5, y - 11.9)


def bore(radius, end):
    def field(x, y, z):
        far = np.maximum(end + radius * .55 - x, 0) / .55
        return np.sqrt(far ** 2 + (y - 4.6) ** 2 + (z - MZ) ** 2) - radius
    return field


class Rock:
    size, blocks = S, {}

    def set(self, x, y, z, block):
        self.blocks[x, y, z] = block


def full(shape, low, high):
    rock = Rock()
    rock.blocks = {}
    carve(rock, [(shape, "clay")], low, high)
    return {at for at, block in rock.blocks.items() if block == "clay" or "stairs" in block}


hill = full(knoll, 1, 12)
STEPS = [(x, 16, 8 - x) for x in range(7, 1, -1)] + [(1, 16, 6)] + [(1, z, 22 - z) for z in range(15, 10, -1)]
for x, z, y in STEPS:
    hill |= {(x, up, z) for up in range(1, y)}
    hill -= {(x, up, z) for up in range(y, 14)}
hill |= {(x, 11, z) for x in range(1, 6) for z in range(5, 12) if (x, 10, z) in hill and (x, z) not in {(1, 11)}}
hill = {at for at in hill if at[1] < 12}
for x, y, z in hill:
    top = (x, y + 1, z) not in hill
    d.set(x, y, z, "grass" if top and (y > 2 or (x + z) % 3) else "cobbles")
skin = full(lambda x, y, z: np.maximum(bore(5.7, .3)(x, y, z), -bore(4.7, 1.2)(x, y, z)), 1, 11)
for x, y, z in skin:
    if (x, y, z) in hill:
        band = (x * 2 + y + int(3 * math.sin(z * .7))) % 9
        d.set(x, y, z, GLASS if band in (0, 1) else "polished_deepslate" if band in (4, 5) else "smooth_basalt")
for x, y, z in full(bore(4.7, 1.2), 1, 10):
    if x <= 9:
        d.clear(x, y, z, x, y, z)

ground(d, lambda x, z: "polished_deepslate" if 1 <= x <= 9 + (z % 3) // 2 and 5 <= z <= 12 and (x + z) % 4 else "smooth_basalt" if 1 <= x <= 9 and 5 <= z <= 12 else
       "grass" if x < 9 and not (z > 14 and x > 6) else "cobbles" if (x * 5 + z * 7) % 9 == 0 else "paving_2" if z in (4, 13) else "paving")
for x, z, y in STEPS:
    d.set(x, y, z, stairs("trim", "west" if z == 16 else "north") if (x, z) != (1, 16) else "trim")

# ---------------------------------------------------------------------------- The roof: two great ribs and half of a third, and copper on the north side only


def curve_(z):
    return 13.4 - 12.6 * ((z - 8.5) / 8.4) ** 2


def sheet(thick, x1, x2, z1=0, z2=19):
    def field(x, y, z):
        slope = 12.6 * 2 * (z - 8.5) / 8.4 ** 2
        far = (y - curve_(z)) / np.sqrt(1 + slope ** 2)
        return np.maximum.reduce([far, -far - thick, x1 - x, x - x2, z1 - z, z - z2])
    return field


carve(d, [(sheet(1.0, 6, 19, 1, 8), "roof")], 3, 14)
for x in (6, 12, 18):
    for z in range(S):
        for y in range(1, 15):
            if d.get(x, y, z) and d.get(x, y, z).startswith("roof"):
                d.clear(x, y, z, x, y, z)
    carve(d, [(sheet(1.45, x, x + 1, 0, 9 if x == 12 else 19), "trim")], 1, 14)
for x in (8, 9, 10, 14, 15, 16):                                          # A strip of glass
    for y in range(9, 12):
        for z in range(2, 6):
            if d.get(x, y, z) == "roof":
                d.set(x, y, z, "orange_stained_glass")

# The crane
for x in range(6, 19):
    d.set(x, 11, 8, "wood_beam[axis=x]")
for x in (6, 12, 18):
    d.set(x, 12, 8, "trim")
for x in (9, 15):
    d.set(x, 10, 8, BULB)
for x in (12, 13, 14):
    d.set(x, 10, 8, "waxed_copper_grate" if x == 13 else stairs(COPPER, "east" if x == 12 else "west", top=True))
d.set(13, 9, 8, "waxed_copper_chain[axis=y]")

# ---------------------------------------------------------------------------- The machine, drawn one block further west than it stands


class East:
    """The same drawing, moved one block to the east."""

    def __init__(self, d):
        self.d, self.size = d, d.size

    @property
    def blocks(self):
        return self.d.blocks

    def set(self, x, y, z, block):
        self.d.set(x + 1, y, z, block)

    def get(self, x, y, z):
        return self.d.get(x + 1, y, z)

    def box(self, x1, y1, z1, x2, y2, z2, block):
        self.d.box(x1 + 1, y1, z1, x2 + 1, y2, z2, block)

    def clear(self, x1, y1, z1, x2, y2, z2):
        self.d.clear(x1 + 1, y1, z1, x2 + 1, y2, z2)

    def flight(self, x, *rest):
        self.d.flight(x + 1, *rest)

    def loot(self, x, *rest):
        self.d.loot(x + 1, *rest)

    def life(self, x, *rest):
        self.d.life(x + 1, *rest)


plot, d = d, East(d)


def radius(x):
    nose = 3.45 * np.sqrt(np.clip(1 - ((8.6 - x) / 4.6) ** 2, 0, 1))
    return np.where(x < 4.0, -1, np.where(x < 8.6, nose, np.interp(x, (8.6, 13.4, 13.5, 14.4, 14.41, 16), (3.45, 3.45, 3.0, 3.0, 2.4, 1.7))))


def hull(shrink=0.0, x1=4, x2=16):
    def field(x, y, z):
        return np.maximum.reduce([np.hypot(y - MY, z - MZ) - radius(x) + shrink, x1 - x, x - x2])
    return field


def ribbed(x, y, z):
    return np.maximum(hull()(x, y, z), np.minimum(np.abs(z - MZ), np.abs(y - 4.5)) - .5)


carve(d, [(hull(0, 8), COPPER), (hull(0, 4, 8), GLASS), (lambda *p: np.maximum(ribbed(*p), p[0] - 8), COPPER)], 1, 9, only_full=(GLASS,))
for x, y, z in full(hull(1.05, 5.2, 13.2), 3, 8):
    d.clear(x, y, z, x, y, z)
for x in range(4, 9):                                               # Glass has no slabs, so the nose keeps whole blocks only
    for y in range(1, 9):
        for z in range(4, 13):
            block = d.get(x, y, z) or ""
            if block == GLASS and y < 3:
                d.set(x, y, z, "black_concrete")
            if "waxed_cut_copper_" in block and x < 6:
                d.set(x, y, z, COPPER if y == 4 or z == 8 else None)
for z in (7, 8, 9):
    d.box(8, 2, z, 13, 2, z, "floor")
for x in (8, 13):                                                    # Seams
    for y in range(1, 9):
        for z in range(4, 13):
            if d.get(x, y, z) == COPPER:
                d.set(x, y, z, "waxed_chiseled_copper")
for z in (6, 10):                                                    # Tracks
    for x in range(7, 16):
        d.set(x, 1, z, "polished_blackstone_bricks" if x % 2 else "blackstone")
    d.set(6, 1, z, stairs("blackstone", "east", top=True))
    d.set(16, 1, z, stairs("blackstone", "west", top=True))
# The way in
d.clear(11, 3, 10, 12, 5, 12)
for x in (11, 12):
    d.set(x, 2, 12, stairs(COPPER, "north"))
    d.set(x, 1, 12, COPPER)
    d.set(x, 1, 13, stairs(COPPER, "north"))
    d.set(x, 2, 11, COPPER)
# Windows, and the plate where the sign was
for x in (9, 10, 11):
    d.set(x, 4, 5, "orange_stained_glass")
    d.set(x, 5, 5, "orange_stained_glass")
for x in (8, 9, 10):
    for y in (3, 4, 5):
        d.set(x, y, 11, "tuff" if (x == 9) != (y == 4) else COPPER)
# The engine
for y in (3, 4, 5, 6):
    for z in (7, 8, 9):
        d.set(13, y, z, "waxed_copper_grate" if (y + z) % 2 else COPPER)
d.set(13, 4, 8, "blast_furnace[facing=west,lit=true]")
d.set(16, 4, 8, "waxed_copper_grate")
for z in (7, 9):
    d.box(15, 6, z, 15, 8, z, "waxed_lightning_rod[facing=up]")
# The cabin
for z in (7, 9):
    seat(d, 9, 3, z, "west", "waxed_cut_copper")
d.set(7, 3, 7, "note_block")
d.set(7, 3, 8, "waxed_copper_bulb[lit=true]")
d.set(7, 3, 9, "note_block")
d.set(7, 4, 7, "lever[face=floor,facing=west]")
d.set(7, 4, 9, button("stone", "west"))
d.set(9, 3, 8, "flower_pot")
d.set(12, 3, 7, "barrel[facing=west]")
d.set(12, 4, 7, "yellow_candle[candles=2,lit=true]")
d.loot(12, 3, 9, "workshop", "west")
d.set(11, 7, 8, BULB)
d.life(11, 1, 14, "copper_golem")

# ---------------------------------------------------------------------------- The pit

cellar(d, {(x, 8) for x in range(8, 14)} | {(x, 7) for x in range(9, 13)}, -3, 0, "polished_deepslate", "polished_deepslate")
cellar(d, {(x, z) for x in (10, 11, 12) for z in (4, 5)}, -3, -1, "foundation", "cobbles")
climb(d, 13, -3, 8, "east", 4, material="polished_deepslate", under="polished_deepslate")
d.set(17, 0, 8, "paving")
for x in range(9, 13):
    d.set(x, 1, 8, "air")
    d.set(x, 1, 7, "air")
for x in range(8, 16):
    for z in (7, 8, 9):
        if (d.get(x, 1, z) or "").startswith(COPPER):
            d.clear(x, 1, z, x, 1, z)
for x, thing in ((8, "cauldron"), (9, "black_carpet"), (11, "heavy_weighted_pressure_plate"), (12, "black_carpet")):
    d.set(x, -3, 8 if x != 11 else 7, thing)
d.set(9, -3, 7, "water_cauldron[level=1]")
d.set(9, -1, 7, None)
d.set(11, -4, 6, "polished_deepslate")
d.box(11, -3, 6, 11, -2, 6, "air")
d.set(11, -3, 6, "brown_banner[rotation=0]")
d.loot(10, -3, 4, "vault", "south")
d.set(12, -3, 4, "barrel[facing=up]")
d.set(12, -2, 4, "candle[candles=3,lit=true]")
d.set(12, -3, 5, "decorated_pot[facing=west]")
d.set(11, 0, 4, BULB)
d.set(8, 0, 8, BULB)

d = plot

# ---------------------------------------------------------------------------- Bench, racks, boots

for x in range(9, 18):
    for y in (1, 2):
        put(d, x, y, 1, "wall")
    if x not in (12, 18):
        put(d, x, 1, 0, stairs("trim", "south"))
for x in (9, 10, 11):
    d.set(x, 1, 3, "wood_slab[type=top]")
put(d, 8, 1, 3, "smithing_table")
d.set(9, 2, 3, "anvil[facing=north]")
d.set(10, 2, 3, "black_stained_glass")
d.set(11, 2, 3, "yellow_candle[candles=3,lit=true]")
d.set(13, 1, 2, "smithing_table")
d.set(14, 1, 2, "stonecutter[facing=south]")
d.set(15, 1, 2, "blast_furnace[facing=south,lit=true]")
d.set(15, 2, 2, "waxed_copper_block")
d.set(16, 1, 2, "water_cauldron[level=2]")
for y in (1, 2, 3):                                                  # Panes for the nose, one still in its blanket
    d.set(13, y, 4, "wood_fence")
    d.set(16, y, 4, "wood_fence")
    d.set(14, y, 4, GLASS if y < 3 else "brown_wool")
    d.set(15, y, 4, GLASS if y != 2 else "brown_wool")
d.loot(17, 1, 3, "workshop", "west")
d.set(17, 1, 2, "barrel[facing=up]")
d.set(17, 1, 4, "barrel[facing=west]")
d.set(17, 2, 4, "potted_fern")
d.life(12, 1, 3, "copper_golem")
# A drip tray, a barrow, a hose
d.set(16, 1, 14, "black_carpet")
d.set(17, 1, 14, "cauldron")
d.set(18, 1, 13, "barrel[facing=up]")
d.set(18, 2, 13, "black_candle[candles=1,lit=false]")
d.set(18, 1, 14, "barrel[facing=south]")
for z in (6, 10):
    d.set(17, 1, z, "black_carpet")
for x, z in ((14, 16), (15, 16), (16, 16), (18, 16)):
    put(d, x, 1, z, BLOOM if x % 2 else LEAVES)
for x in (18,):
    hang(d, x, math.floor(curve_(12.5)) - 2, 13, 3)
    hang(d, x, math.floor(curve_(11.5)) - 2, 11, 2)
lamp(d, 15, 18)

# ---------------------------------------------------------------------------- Lunch

for x, z, y, n in ((0, 15, 7, 4), (0, 13, 9, 5), (0, 12, 10, 3), (2, 17, 5, 3), (3, 17, 4, 2), (1, 17, 6, 5), (0, 16, 6, 3), (0, 9, 9, 3), (0, 6, 9, 4), (2, 1, 5, 3), (4, 1, 5, 4)):
    hang(d, x, y, z, n)
for x, z in ((0, 17), (2, 18), (3, 17), (0, 14), (4, 18), (0, 1), (1, 0), (5, 0)):
    put(d, x, 1, z, BLOOM if x % 2 else LEAVES)

d.set(6, 11, 8, "wood_beam[axis=x]")
table(d, 4, 12, 9)
table(d, 4, 12, 8)
d.set(4, 13, 8, "cake[bites=3]")
d.set(4, 13, 9, "flower_pot")
seat(d, 5, 12, 8, "west")
seat(d, 3, 12, 9, "east")
d.set(4, 12, 11, stairs("wood", "west"))
d.set(2, 12, 6, "campfire[lit=true]")
d.set(2, 13, 6, "cauldron")
d.loot(5, 12, 6, "pantry", "south")
d.tree(3, 12, 5, height=3, radius=1.7, leaves="azalea_leaves", trunk="wood_log")
d.save()
