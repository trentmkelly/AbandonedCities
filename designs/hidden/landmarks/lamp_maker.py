"""The lamp maker's: a fan of lamps for a front, and behind it the largest lamp of all, which has only half its glass.

  Front   every shape he ever made, on one wall, all lit
  Hall    west the glass furnace, with globes still on their pipes; east the coppersmith's side and the stairs
  Roof    the great lamp in its cradle. Go in through the side that is still open
  Below   sand in three colours. Behind a cloth, the one lamp he did not make, and never understood
"""
from workly import *

d = Design("lamp_maker", "Lamp maker", type="work", size=17, world="hidden")
COPPER, SHEET = "waxed_cut_copper", "waxed_copper_block"
hall = rounded(1, 2, 15, 10, 3) | {(x, z) for x in range(1, 16) for z in range(8, 11)}
GX, GY, GZ = 8, 11, 6                                                # The middle of the great lamp

ground(d, lambda x, z: "floor" if (x, z) in hall else ("paving_2" if round(math.hypot(x - 8, z - 11)) in (3, 6) else "paving") if z > 10 else "grass")

fill(d, rim(hall), 1, 5, "wall")
fill(d, hall, 5, 5, "flat_roof")
fill(d, rim(hall), 5, 5, "trim")
skirt(d, hall, 1, only=lambda x, z: z < 11)
skirt(d, hall, 5, top=True, only=lambda x, z: z < 11)
for x, z in rim(hall):
    if z < 10:
        d.set(x, 6, z, "trim" if (x + z) % 3 == 0 else slab("trim"))
for z in (5, 8):
    for x in (1, 15):
        d.box(x, 2, z, x, 3, z, "orange_stained_glass")
        d.set(x, 4, z, "trim")
round_hole(d, 11, 1, 2, "x", fill="yellow_stained_glass")
d.clear(6, 1, 2, 6, 2, 2)
d.set(6, 3, 2, "trim")

# ---------------------------------------------------------------------------- The fan

for x in range(17):
    for y in range(1, 10):
        far = math.hypot(x - 8, y - 1)
        ring = round(far)
        if ring > 8:
            continue
        d.set(x, y, 10, "wall")
        d.set(x, y, 11, {8: "trim", 7: "accent", 3: "roof", 2: "roof"}.get(ring, "wall"))
for y in range(1, 10):                                               # Its rim, smoothed
    for x in range(17):
        if d.get(x, y, 11) == "trim" and d.get(x, y + 1, 11) is None and y > 1:
            for z in (10, 11):
                if d.get(x - 1, y, z) is None or d.get(x + 1, y, z) is None:
                    d.set(x, y, z, stairs("trim", "east" if x < 8 else "west"))
                else:
                    d.set(x, y, z, "trim")
SHAPES = [BULB, LANTERN, "ochre_froglight[axis=z]", "candle[candles=3,lit=true]", "waxed_exposed_copper_bulb[lit=true]", "waxed_copper_lantern[hanging=true]", "shroomlight",
          "orange_candle[candles=4,lit=true]", "waxed_weathered_copper_bulb[lit=true]", "lantern[hanging=false]", "candle[candles=1,lit=true]", "waxed_oxidized_copper_bulb[lit=true]"]
for x in range(17):                                                  # Small ones stand or hang in a niche, big ones fill it
    for y in range(2, 9):
        if (x + y) % 2 and 3 <= round(math.hypot(x - 8, y - 1)) <= 6 and math.hypot(x - 8, y - 1) > 3.2:
            d.set(x, y, 11, SHAPES[(abs(x - 8) * 5 + y * 4) % len(SHAPES)])
for x, y in ((0, 2), (16, 2), (2, 7), (14, 7), (8, 9)):
    d.set(x, y, 11, BULB)
round_hole(d, 8, 1, 11, "x", foot=True, material="roof")
round_hole(d, 8, 1, 10, "x", foot=True, material="roof")
d.box(7, 1, 10, 9, 3, 10, "air")
round_hole(d, 8, 1, 10, "x", foot=True, material="roof")
rolling_stone(d, 5, 1, 9, "x", "polished_deepslate", "chiseled_deepslate")
for x in (2, 14):                                                    # Props behind it, where it rises above the roof
    d.set(x, 6, 9, stairs("trim", "south"))
for x in (5, 11):
    d.set(x, 6, 9, "trim")
    d.set(x, 7, 9, stairs("trim", "south"))

# ---------------------------------------------------------------------------- The great lamp

for x in range(4, 13):
    for y in range(7, 16):
        for z in range(2, 11):
            dx, dy, dz = x - GX, y - GY, z - GZ
            far = math.sqrt(dx * dx + dy * dy + dz * dz)
            if not 2.95 < far <= 3.95:
                continue
            rib = dx == 0 or dz == 0 or dy == 0
            if rib:
                d.set(x, y, z, COPPER)
            elif dx < 0 or dx == 1 and dy < 0:
                d.set(x, y, z, "yellow_stained_glass" if dy > 0 else "orange_stained_glass")
for x, z in ((8, 6), (7, 6), (9, 6), (8, 5), (8, 7)):
    d.set(x, 6, z, "trim")
for side in ORDER:                                                   # Cradle
    dx, dz = SIDES[side]
    d.set(8 + 2 * dx, 6, 6 + 2 * dz, stairs("trim", side))
    d.set(8 + 3 * dx, 6, 6 + 3 * dz, stairs("trim", side))
    d.set(8 + 2 * dx, 7, 6 + 2 * dz, "trim_wall")
d.box(7, 7, 5, 9, 7, 7, "trim_slab[type=bottom]")
d.set(8, 7, 6, "trim")
d.box(8, 9, 6, 8, 10, 6, "waxed_copper_grate")
d.set(8, 11, 6, "waxed_copper_bulb[lit=false]")
d.set(8, 12, 6, "waxed_copper_grate")
d.set(8, 13, 6, "waxed_copper_chain[axis=y]")
d.set(8, 15, 6, "waxed_chiseled_copper")
d.set(8, 16, 6, "waxed_lightning_rod[facing=up]")
for x, z in ((9, 6), (10, 6), (9, 5), (9, 7), (10, 5), (10, 7), (7, 6), (7, 5), (7, 7), (8, 5), (8, 7), (6, 6), (6, 5), (6, 7), (8, 4), (8, 8), (7, 4), (7, 8), (9, 4), (9, 8)):
    d.set(x, 8, z, COPPER)
    d.clear(x, 9, z, x, 10, z)
for z in (5, 6, 7):                                                  # The way in, over the scaffolding
    d.clear(11, 9, z, 12, 10, z)
    for x in (11, 12):
        d.set(x, 8, z, "wood_slab[type=top]")
for z in (5, 7):
    d.box(12, 6, z, 12, 7, z, "wood_fence")
    d.box(12, 9, z, 12, 13, z, "wood_fence")
d.set(12, 12, 6, "wood_slab[type=top]")
d.set(12, 13, 6, "waxed_copper_lantern[hanging=false]")
d.set(12, 9, 5, "wood_fence")
d.flight(13, 6, 7, "north", 3, material="wood", under="wood")
d.set(7, 9, 7, "candle[candles=2,lit=true]")
seat(d, 8, 9, 4, "south")
# Panes that wait for their turn, tools, a bed of herbs
for i, x in enumerate((3, 4)):
    for z in (4, 5):
        d.set(x, 6, z, "yellow_stained_glass" if (x + z) % 2 else "orange_stained_glass")
d.set(3, 7, 4, "orange_stained_glass")
d.set(3, 6, 6, "waxed_copper_grate")
d.loot(3, 6, 7, "home", "south")
d.set(2, 6, 7, "barrel[facing=up]")
d.set(2, 7, 7, "potted_torchflower")
for x, z in ((14, 9), (13, 9), (12, 9), (3, 8), (3, 9), (4, 9)):
    put(d, x, 6, z, BLOOM if x % 2 else LEAVES)
seat(d, 8, 6, 9, "north")
seat(d, 7, 6, 9, "north")
seat(d, 9, 6, 9, "north")

# ---------------------------------------------------------------------------- Glass

kiln = disc(4, 5, 1.5)
fill(d, kiln, 1, 3, "mud_bricks")
fill(d, disc(4, 5, 1), 4, 4, "resin_bricks")
d.set(5, 1, 5, "blast_furnace[facing=east,lit=true]")
d.set(5, 2, 5, "shroomlight")
d.set(5, 3, 5, "resin_brick_stairs[facing=west,half=bottom]")
d.set(4, 1, 6, "furnace[facing=south,lit=true]")
d.set(4, 2, 6, "shroomlight")
d.set(4, 3, 6, "resin_brick_stairs[facing=north,half=bottom]")
d.box(3, 4, 4, 3, 11, 4, "mud_bricks")
for side in ORDER:
    dx, dz = SIDES[side]
    d.set(3 + dx, 11, 4 + dz, stairs("trim", opposite(side), top=True))
d.set(3, 12, 4, "campfire[lit=true]")
for z, glass, end in ((8, "orange_stained_glass", 4), (7, "yellow_stained_glass", 3)):      # Globes on their pipes
    table(d, 2, 1, z)
    d.set(end, 2, z, glass)
    for x in range(2, end):
        d.set(x, 2, z, "waxed_lightning_rod[facing=east]")
d.set(3, 1, 8, "wood_fence")
d.set(6, 1, 8, "smooth_stone")
d.set(6, 2, 8, "honey_block")
d.set(6, 1, 0, "water_cauldron[level=3]")
d.set(7, 1, 3, "decorated_pot[facing=south]")

# ---------------------------------------------------------------------------- Copper

for x, thing in ((9, "waxed_copper_lantern[hanging=false]"), (10, None), (11, "waxed_copper_bulb[lit=false]"), (12, "candle[candles=2,lit=true]")):
    table(d, x, 1, 3)
    if thing:
        d.set(x, 2, 3, thing)
d.set(10, 2, 3, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
seat(d, 10, 1, 4, "north")
seat(d, 12, 1, 5, "north")
d.set(8, 1, 3, "anvil[facing=east]")
d.set(14, 1, 7, SHEET)
d.set(14, 2, 7, SHEET)
d.set(13, 1, 7, "waxed_cut_copper_slab")
d.set(14, 3, 7, "waxed_copper_grate")
d.loot(14, 1, 6, "workshop", "west")
d.set(14, 1, 4, "barrel[facing=up]")
d.set(14, 2, 4, "cake[bites=3]")
d.flight(9, 1, 8, "east", 5, material="wood", under="wood")
for x in (10, 11, 12):
    put(d, x, 6, 7, "wood_fence")
for x in (6, 10):
    for z in (5, 9):
        if d.get(x, 4, z) is None:
            pendant(d, x, 4, z, BULB if x == 6 else "waxed_copper_lantern[hanging=true]")
d.life(6, 1, 6, "copper_golem")
d.life(10, 1, 6, "copper_golem")

# ---------------------------------------------------------------------------- Sand, and what is behind it

cellar(d, {(x, z) for x in range(2, 7) for z in range(3, 9)}, -3, -1)
cellar(d, {(x, z) for x in range(9, 12) for z in range(4, 7)}, -3, -1, "deepslate_bricks", "deepslate_tiles")
shaft(d, 6, 3, -3, "west")
for z, sand in ((8, "sand"), (7, "sand"), (5, "red_sand"), (6, "red_sand"), (3, "smooth_sandstone")):
    d.set(2, -3, z, sand)
    if z % 2 == 0:
        d.set(2, -2, z, sand)
    d.set(3, -3, z, slab("wood") if z in (4,) else None)
d.set(4, -3, 8, "decorated_pot[facing=north]")
d.set(5, -3, 8, "decorated_pot[facing=north]")
d.set(4, 0, 6, BULB)
d.box(7, -3, 5, 8, -2, 5, "air")
d.set(7, -4, 5, "cobbles")
d.set(8, -4, 5, "cobbles")
d.set(7, -3, 5, "brown_banner[rotation=4]")
d.set(12, -2, 5, "sea_lantern")
for z in (4, 6):
    d.set(12, -2, z, "polished_deepslate")
d.set(9, -3, 4, "lectern[facing=west,has_book=true]")
d.set(10, -3, 5, "brown_carpet")
d.loot(10, -3, 6, "vault", "north")
seat(d, 9, -3, 6, "east")

# ---------------------------------------------------------------------------- Court and yard

for x, z, kind in ((2, 14, BULB), (14, 14, "ochre_froglight"), (4, 16, None), (12, 16, None)):
    if kind:
        d.set(x, 1, z, "trim")
        d.set(x, 2, z, "trim_wall")
        d.set(x, 3, z, kind)
        d.set(x, 4, z, slab("roof"))
        for side in ORDER:
            dx, dz = SIDES[side]
            d.set(x + dx, 1, z + dz, BLOOM if dx else "fern")
            d.set(x + dx, 0, z + dz, "grass")
for x in (4, 12):
    seat(d, x, 1, 15, "north")
    seat(d, x + (1 if x == 4 else -1), 1, 15, "north")
for x, z in ((0, 9), (0, 6), (16, 9), (16, 6), (16, 3), (0, 3), (1, 1), (15, 1), (4, 0), (12, 0), (16, 0), (0, 0), (9, 0)):
    put(d, x, 1, z, BLOOM if (x + z) % 3 == 0 else LEAVES)
for x, z in ((2, 0), (14, 0), (0, 5), (16, 5), (10, 0), (3, 1), (0, 1)):
    put(d, x, 1, z, ("fern", "torchflower", "short_grass")[(x + z) % 3])
d.box(5, 0, 0, 7, 0, 1, "cobbles")
d.set(7, 1, 0, "barrel[facing=up]")
d.set(8, 1, 0, "yellow_stained_glass")
d.set(5, 1, 0, "composter[level=3]")
for x, z, n in ((0, 7, 4), (16, 7, 4), (0, 4, 2), (16, 4, 3), (4, 1, 3), (13, 1, 3), (8, 1, 3)):
    hang(d, x, 4, z, n)
d.save()
