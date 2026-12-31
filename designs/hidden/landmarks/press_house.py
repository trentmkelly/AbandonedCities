"""The press house: red grapes and glow berries, trodden, pressed, stored and tasted.

  Front       a pergola like the ribs of a boat, with a long table under it and rather a lot of glasses
  East        juice runs downhill: the press, the vat for berries, the vat for grapes
  North-west  the round house of the one who made it
  Below       the casks, three high and three wide. One of them sounds hollow
"""
from workly import *

d = Design("press_house", "Press house", type="work", size=17, world="hidden")
MASH, GOLD = "nether_wart_block", "honey_block"
HX, HZ = 4, 4
house = disc(HX, HZ, 3.4)
VX = 12
grape, berry, base = disc(VX, 12, 2.3), disc(VX, 7, 2.3), disc(VX, 2, 2.3)

ground(d, lambda x, z: "floor" if (x, z) in house else "foundation" if (x, z) in grape | berry | base else
       "grass" if x > 14 or z < 1 or (x < 1 and z < 15) else "cobbles" if (x * 7 + z * 5) % 6 == 0 else "paving_2" if z in (9, 15) else "paving")

# ---------------------------------------------------------------------------- The cellar

hall = {(x, z) for x in range(1, 16) for z in range(1, 12)}
cellar(d, {(x, z) for x in range(6, 11) for z in range(14, 16)}, -4, -2, "foundation", "cobbles")
cellar(d, hall, -4, -1, "foundation", "cobbles")
for x, z in hall:
    d.set(x, -5, z, "paving_2" if 4 <= x <= 12 and (x + z) % 2 else "paving")


def cask(x, z, facing, deep=3, hollow=False):
    """A great cask on its side; x, z is the middle of its face, which looks towards `facing`."""
    dx, dz = SIDES[opposite(facing)]
    wx, wz = abs(dz), abs(dx)
    axis = "x" if dx else "z"
    lo, hi = ("north", "south") if dx else ("west", "east")
    for n in range(deep):
        for by in (-1, 0, 1):
            for up in (0, 1, 2):
                hoop = n == 0
                at = (x + dx * n + wx * by, -4 + up, z + dz * n + wz * by)
                if by and up != 1:
                    d.set(*at, stairs("waxed_cut_copper" if hoop else "wood", hi if by < 0 else lo, top=up == 0))
                else:
                    d.set(*at, f"wood_log[axis={axis}]" if hoop and (by or up != 1) else log("wood_beam", axis))
    if hollow:
        for n in range(deep):
            d.box(x + dx * n, -4, z + dz * n, x + dx * n, -3, z + dz * n, "air")
        d.door(x, -4, z, opposite(facing))
    else:
        d.set(x, -3, z, f"barrel[facing={facing}]")
        d.set(x - dx, -4, z - dz, "flower_pot" if (x + z) % 2 else "cauldron")
        d.set(x - dx, -3, z - dz, f"tripwire_hook[facing={facing}]")


for z in (2, 6, 10):
    cask(3, z, "east")
    cask(13, z, "west")
cask(8, 11, "north", 3, hollow=True)
d.box(4, -4, 1, 4, -1, 1, "wood_beam[axis=y]")
d.box(12, -4, 1, 12, -1, 1, "wood_beam[axis=y]")
for x in (4, 12):
    for z in (4, 8):
        d.box(x, -4, z, x, -1, z, "accent")
        for side in ("north", "south"):
            d.set(x, -1, z + SIDES[side][1], stairs("trim", opposite(side), top=True))
for x, z in ((5, 3), (11, 3), (5, 9), (11, 9)):
    d.set(x, -1, z, LANTERN)
for x, z in ((6, 11), (10, 11), (5, 11), (11, 11)):
    d.set(x, -4, z, "barrel[facing=north]")
    d.set(x, -3, z, "barrel[facing=north]")
d.set(5, -2, 11, "barrel[facing=up]")
d.set(11, -2, 11, "candle[candles=4,lit=true]")
# Down from the yard
climb(d, 9, -4, 4, "south", 5, width=2, material="trim", under="foundation")
d.box(8, -4, 9, 9, -1, 9, "foundation")
d.set(7, -4, 6, "composter[level=8]")
d.set(7, -4, 5, "barrel[facing=up]")
d.set(7, -3, 5, "red_candle[candles=4,lit=false]")
d.loot(7, -4, 7, "pantry", "west")
d.loot(10, -4, 1, "workshop", "south")
d.set(6, -4, 1, "crafting_table")
d.set(7, -4, 1, "wood_slab[type=top]")
d.set(7, -3, 1, "brewing_stand")
# Behind the hollow one
d.loot(6, -4, 15, "vault", "east")
d.set(6, -4, 14, "barrel[facing=up]")
d.set(6, -3, 14, "candle[candles=2,lit=true]")
seat(d, 7, -4, 15, "north")
d.set(9, -4, 14, "decorated_pot[facing=north]")
d.set(8, -1, 14, BULB)
shaft(d, 10, 15, -4, "west")

# ---------------------------------------------------------------------------- Vats and press


def vat(cells, top, mash):
    fill(d, cells, 1, top, "wall")
    fill(d, inner(cells), top, top, "air")
    fill(d, inner(cells), top - 1, top - 1, mash)
    for x, z in inner(cells):
        d.clear(x, top, z, x, top, z)
    fill(d, rim(cells), top, top, "trim")


vat(grape, 2, MASH)
vat(berry, 3, GOLD)
fill(d, base, 1, 4, "wall")
fill(d, rim(base), 4, 4, "trim")
d.set(VX, 2, 9, "air")
for x, z, y in ((VX, 9, 3), (VX, 4, 4)):                             # Spouts from one to the next
    d.set(x, y, z, stairs("waxed_cut_copper", "north"))
d.set(VX, 2, 10, GOLD)
d.set(VX, 2, 9, "waxed_copper_grate")
d.set(9, 1, 12, stairs("trim", "east"))
d.set(9, 1, 11, stairs("trim", "east"))
d.set(9, 1, 13, stairs("trim", "east"))
d.set(10, 2, 9, stairs("trim", "north"))
d.set(10, 1, 9, "wall")
d.set(10, 1, 10, stairs("trim", "north"))
d.set(10, 3, 4, stairs("trim", "north"))
d.set(10, 1, 4, "wall")
d.set(10, 2, 4, "wall")
for x, z in ((11, 13), (13, 11), (13, 13)):
    d.set(x, 2, z, "red_carpet")
d.set(VX, 2, 8, "waxed_copper_grate")
d.life(VX, 2, 12, "copper_golem")
# The basket, the screw, the frame
for x in (11, 12, 13):
    for z in (1, 2, 3):
        d.box(x, 5, z, x, 6, z, "wood_beam[axis=y]")
        d.set(x, 7, z, MASH)
for x, side in ((10, "east"), (14, "west")):
    for z in (1, 2, 3):
        d.set(x, 5, z, f"wood_trapdoor[facing={opposite(side)},half=top,open=true]")
        d.set(x, 6, z, f"waxed_copper_trapdoor[facing={opposite(side)},half=top,open=true]")
for z, side in ((0, "south"), (4, "north")):
    for x in (11, 12, 13):
        d.set(x, 5, z, f"wood_trapdoor[facing={opposite(side)},half=top,open=true]")
        d.set(x, 6, z, f"waxed_copper_trapdoor[facing={opposite(side)},half=top,open=true]")
d.set(VX, 8, 2, "foundation")
for side in ORDER:
    dx, dz = SIDES[side]
    d.set(VX + dx, 8, 2 + dz, stairs("wood", opposite(side)))
d.box(VX, 9, 2, VX, 14, 2, "waxed_cut_copper")
for x in (9, 10, 11, 13, 14, 15):
    d.set(x, 9, 2, "wood_fence")
for x in (9, 15):
    d.box(x, 1, 2, x, 12, 2, "wood_beam[axis=y]")
    d.set(x, 9, 2, "wood_beam[axis=y]")
    for z, side in ((1, "south"), (3, "north")):
        d.set(x, 1, z, stairs("trim", side))
        d.set(x, 11, z, stairs("wood", side, top=True))
for x in (10, 14):
    d.set(x, 9, 2, "air")
    d.blocks.pop((x, 9, 2))
for x, side in ((11, "east"), (13, "west")):
    d.set(x, 9, 2, "wood_fence")
d.box(8, 12, 2, 16, 12, 2, "wood_beam[axis=x]")
d.set(8, 12, 2, stairs("wood", "east", top=True))
d.set(16, 12, 2, stairs("wood", "west", top=True))
for x in range(8, 17):                                             # Its little roof
    d.set(x, 13, 1, stairs("roof", "south"))
    d.set(x, 13, 3, stairs("roof", "north"))
    if x != VX:
        d.set(x, 13, 2, "roof")
    d.set(x, 14, 2, slab("roof")) if x != VX else None
d.set(VX, 14, 2, "waxed_chiseled_copper")
d.set(VX, 15, 2, "waxed_lightning_rod[facing=up]")

# ---------------------------------------------------------------------------- The round house

fill(d, rim(house), 1, 4, "wall")
for x, z in rim(house):
    if (x + z) % 2 == 0:
        d.set(x, 4, z, "accent")
lathe(d, HX, HZ, [(5, 4.4), (5.5, 4.4), (5.51, 3.9), (6.5, 3.5), (7.4, 2.6), (8.1, 1.5), (8.5, .8), (9.6, .5)], 5, 9, "roof")
skirt(d, house, 1, only=lambda x, z: not (3 <= x <= 5 and z > 5))
round_hole(d, 4, 1, 7, "x", foot=True)
d.set(1, 2, 4, "orange_stained_glass")
d.set(1, 3, 4, "orange_stained_glass")
d.set(7, 2, 4, "orange_stained_glass")
d.set(7, 3, 4, "orange_stained_glass")
d.set(4, 2, 1, "orange_stained_glass")
d.set(4, 3, 1, "orange_stained_glass")
d.bed(2, 1, 4, "north", "yellow")
d.set(3, 1, 2, "barrel[facing=up]")
d.set(3, 2, 2, "candle[candles=1,lit=true]")
d.set(4, 1, 2, "bookshelf")
d.set(5, 1, 2, "smoker[facing=south,lit=true]")
d.set(5, 2, 2, "flower_pot")
d.set(6, 1, 3, "water_cauldron[level=3]")
table(d, 6, 1, 5)
d.set(6, 2, 5, "cake[bites=3]")
d.set(5, 1, 4, "brown_carpet")
d.set(4, 1, 4, "yellow_carpet")
d.set(3, 1, 4, "brown_carpet")
d.set(4, 1, 5, "orange_carpet")
pendant(d, 4, 4, 4)
d.loot(2, 1, 5, "home", "east")

# ---------------------------------------------------------------------------- The pergola


def arch(x):
    return 8.4 - 3.9 * ((x - 8) / 7) ** 2


RIBS = (9, 12, 15)
for z in RIBS:
    for x in (1, 15):
        fern(d, x, 1, z, 4, sides=("east",) if x == 1 else ("west",), foot=False)
    for x in range(1, 16):
        y, n = arch(x), arch(min(15, max(1, x + (1 if x < 8 else -1))))
        for up in range(math.floor(y), max(math.floor(y), math.floor(n) - 1) + 1):
            d.set(x, up, z, "wood_beam[axis=x]")
        if y % 1 >= .5:
            put(d, x, math.floor(y) + 1, z, slab("wood"))
for z in range(9, 17):
    for x in range(1, 16):
        y = math.floor(arch(x))
        if z in RIBS or z == 16:
            if d.random.random() < (.2 if z != 16 else .3) and abs(x - 8) > 2:
                put(d, x, y + (1 if z != 16 else 0), z, LEAVES)
            continue
        if x in (1, 4, 8, 12, 15):
            d.set(x, y, z, "wood_beam[axis=z]")
        elif d.random.random() < .84:
            d.set(x, y, z, BLOOM if d.random.random() < .3 else LEAVES)
            if d.random.random() < .3:
                put(d, x, y + 1, z, LEAVES)
        if (x * 3 + z * 7) % 5 == 0 and d.get(x, y, z) and 1 < x < 15:
            length = 3 if y > 6 else 2
            if (x + z) % 3 == 0:
                for i in range(length):
                    if d.get(x, y - 1 - i, z) is None:
                        d.set(x, y - 1 - i, z, "weeping_vines" if i == length - 1 else "weeping_vines_plant")
            else:
                hang(d, x, y - 1, z, length, berries=(0, 1))
for x in (4, 12):
    d.set(x, math.floor(arch(x)) - 1, 15, LANTERN)
d.set(8, math.floor(arch(8)) - 1, 12, LANTERN)
for x in (1, 15):
    for z in (10, 11, 13, 14):
        hang(d, x, 3, z, 2)

# ---------------------------------------------------------------------------- The table

GLASS = ["red", "orange", "yellow", "white", "brown", "red"]
for i, z in enumerate(range(10, 15)):
    table(d, 4, 1, z)
    d.set(4, 2, z, "brewing_stand" if z == 12 else f"{GLASS[i]}_candle[candles={(3, 4, 1, 4, 2)[i]},lit=false]")
    if z != 13:
        seat(d, 3, 1, z, "east")
    if z not in (10,):
        seat(d, 5, 1, z, "west")
d.set(6, 1, 10, stairs("wood", "south"))                             # Pushed back
d.set(2, 1, 13, "barrel[facing=east]")
d.set(2, 2, 13, "red_candle[candles=2,lit=false]")
d.set(2, 1, 9, "composter[level=8]")
d.set(3, 1, 9, "composter[level=8]")
d.set(2, 2, 9, "red_candle[candles=4,lit=false]")
d.set(3, 2, 9, "orange_candle[candles=4,lit=false]")
d.life(6, 1, 8, "copper_golem")

# Around the stairs, and in the beds
for z in (4, 5, 6, 7):
    put(d, 10, 1, z, "wood_fence")
for x in (8, 9):
    put(d, x, 1, 3, "wood_fence")
for x, z in ((0, 9), (0, 11), (0, 12), (16, 14), (16, 10), (16, 5), (15, 5), (15, 8), (16, 2), (0, 1), (1, 0), (7, 0), (8, 0)):
    put(d, x, 1, z, BLOOM if (x + z) % 3 == 0 else LEAVES)
for x, z in ((16, 12), (16, 7), (15, 7), (0, 7), (3, 0), (5, 0), (0, 13), (16, 0), (10, 0)):
    put(d, x, 1, z, ("fern", "torchflower", "short_grass")[(x + z) % 3])
d.set(16, 1, 16, "decorated_pot[facing=south]")
d.set(0, 1, 16, "decorated_pot[facing=south]")
d.save()
