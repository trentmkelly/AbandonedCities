"""The bakery. The whole street baked here: one great hive, one small one.

  Great hive  a round oven in the middle with a mouth on three sides, tables along the wall, and on its warm back the baker's bed
  Small hive  flour, and behind the sacks the hatch to the cool cellar where the sourdough lives
  Front       a bench for those who wait, a hatch to be served at, a pie that is still cooling
"""
from workly import *

d = Design("bakery", "Bakery", type="work", size=17, world="hidden")
CX, CZ, SX, SZ = 8, 7, 13, 13
BRICK, WARM = "mud_bricks", "resin_bricks"

big, small = disc(CX, CZ, 6.4), disc(SX, SZ, 3.2)
wheat = {(x, z) for x, z in disc(1, 1, 3.4) | disc(15, 1, 3.4) if 0 <= x < 17 and 0 <= z < 17}
near = {b for at in big for b in beside(*at)}


def path(x, z):
    if (x, z) in wheat and (x, z) not in big | near:
        return "farmland[moisture=7]" if (x + z) % 5 else "grass"
    if (x, z) in inner(big):
        return WARM if math.hypot(x - 8, z - 6) < 3.3 else "floor"
    if (x, z) in inner(small):
        return "floor"
    return "grass" if (x < 2 and z < 12) or (x > 14 and z < 9) else "paving_2" if (x * 5 + z * 3) % 7 == 0 else "paving"


ground(d, path)
for x, z in wheat:
    if (d.get(x, 0, z) or "").startswith("farmland"):
        d.set(x, 1, z, f"wheat[age={7 if (x * 3 + z) % 4 else 5}]")

# ---------------------------------------------------------------------------- Two hives

fill(d, rim(small) - inner(big), 1, 3, "wall")
lathe(d, SX, SZ, [(4 + i / 5, 3.45 * math.sqrt(max(0, 1 - (i / 5 / 4) ** 1.8))) for i in range(21)], 4, 7,
      lambda x, y, z: "trim" if y == 6 else "roof")
fill(d, inner(big), 1, 5, None)
for x, z in inner(big):
    d.clear(x, 1, z, x, 8, z)
fill(d, rim(big), 1, 4, "wall")
fill(d, {at for at in rim(big) if (at[0] + at[1]) % 2}, 4, 4, "accent")
lathe(d, CX, CZ, [(5 + i / 5, 6.75 * math.sqrt(max(0, 1 - (i / 5 / 9.2) ** 1.7))) for i in range(47)], 5, 13,
      lambda x, y, z: "trim" if y in (7, 10) else "roof")
skirt(d, big, 1, only=lambda x, z: not (6 <= x <= 10 and z > 10) and (x, z) not in small)

# Small eyes in both bands of the dome, and windows in the wall
for y, reach in ((7, 7), (10, 6)):
    for k in range(8):
        a = math.radians(45 * k + (22.5 if y == 10 else 0))
        for far in (reach, reach - .5, reach - 1, reach - 1.5):
            at = round(CX + far * math.cos(a)), y, round(CZ + far * math.sin(a))
            if d.get(*at) and d.get(*at).startswith("trim"):
                d.set(*at, "orange_stained_glass")
round_hole(d, 13, 1, 16, "x", fill="yellow_stained_glass")
for x, z in ((2, 7), (14, 7), (3, 3), (13, 3), (2, 9), (14, 5)):
    if (x, z) in rim(big):
        d.box(x, 2, z, x, 3, z, "yellow_stained_glass")
        d.set(x, 4, z, "trim")

# ---------------------------------------------------------------------------- The porch

for x in (6, 10):
    d.box(x, 1, 14, x, 3, 14, "wood_beam[axis=y]")
    d.set(x, 1, 15, stairs("trim", "north"))
    d.box(x, 1, 13, x, 4, 13, "wall")
d.box(6, 4, 14, 10, 4, 14, "roof")
d.box(7, 5, 14, 9, 5, 14, stairs("roof", "north"))
for x, side in ((5, "east"), (11, "west")):
    put(d, x, 4, 14, stairs("roof", side))
for x, side in ((6, "east"), (10, "west")):
    d.set(x, 5, 14, stairs("roof", side))
d.box(6, 4, 15, 10, 4, 15, stairs("roof", "north"))
for z in (13, 14):
    round_hole(d, 8, 1, z, "x", tall=3, foot=True)
d.set(8, 3, 14, LANTERN)

# ---------------------------------------------------------------------------- The oven

oven = disc(8, 6, 2.3)
fill(d, oven, 1, 4, BRICK)
fill(d, rim(oven), 4, 4, WARM)
d.clear(7, 2, 7, 9, 3, 8)
for x, side in ((7, "west"), (9, "east")):
    d.set(x, 3, 8, stairs("resin_brick", side, top=True))
    d.set(x, 2, 7, "brown_mushroom_block")
d.box(7, 1, 8, 9, 1, 8, "smooth_stone")
d.set(8, 2, 6, "campfire[lit=true]")
d.set(8, 3, 6, "air")
d.set(8, 2, 8, button("spruce"))
d.set(6, 2, 6, "smoker[facing=west,lit=true]")
d.set(10, 2, 6, "smoker[facing=east,lit=true]")
for z, side in ((5, "north"), (7, "south")):
    for x in (6, 10):
        d.set(x, 2, z, WARM)
        d.set(x, 3, z, WARM)
d.box(8, 5, 6, 8, 13, 6, BRICK)
d.set(8, 6, 6, "honeycomb_block")
d.set(8, 7, 6, "waxed_chiseled_copper")
d.set(8, 14, 6, "campfire[lit=true]")
for side in ORDER:
    dx, dz = SIDES[side]
    d.set(8 + dx, 14, 6 + dz, stairs("trim", opposite(side), top=True))
    d.set(8 + dx, 15, 6 + dz, slab("roof"))

# Up to the bed
d.flight(11, 1, 3, "west", 4, material="wood", under=BRICK)
d.bed(6, 5, 6, "north", "orange")
d.set(7, 5, 4, "wood_shelf[facing=south]")
d.set(10, 5, 6, "barrel[facing=up]")
d.set(10, 6, 6, "candle[candles=3,lit=true]")
for x in (7, 8, 9):
    d.set(x, 5, 8, "wood_fence")
d.set(6, 5, 7, "wood_fence")
d.set(10, 5, 7, "wood_fence")
d.set(10, 5, 5, "wood_fence")
for x, z in ((7, 5), (7, 6), (7, 7), (8, 7), (9, 7), (9, 6), (9, 5), (8, 5), (8, 4)):
    put(d, x, 5, z, "orange_carpet" if (x + z) % 2 else "brown_carpet")

# ---------------------------------------------------------------------------- Tables along the wall

for x, z, top in ((3, 6, "flower_pot"), (3, 7, button("spruce", "east")), (3, 8, "white_wool_slab"), (3, 9, button("spruce", "east")), (3, 5, button("jungle", "east"))):
    table(d, x, 1, z)
    d.set(x, 2, z, top)
for x, z in ((4, 10), (4, 11), (5, 11)):                            # The counter at the hatch
    d.set(x, 1, z, "barrel[facing=up]")
d.set(4, 2, 10, "decorated_pot[facing=south]")
d.set(5, 2, 11, "cake[bites=3]")
d.set(4, 2, 11, button("spruce"))
for x, z in ((4, 12), (5, 12)):
    d.set(x, 2, z, "air")
    d.set(x, 3, z, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(4, 3, 13, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(5, 3, 13, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(4, 2, 13, button("jungle"))
d.set(4, 1, 13, "barrel[facing=up]")
d.set(5, 1, 13, "barrel[facing=up]")

for x, z in ((13, 5), (13, 6), (13, 7), (13, 8)):                   # Bread that cools down
    table(d, x, 1, z)
    d.set(x, 2, z, "brown_mushroom_block" if z % 3 == 2 else button("spruce", "west"))
    if (x, 3, z) not in d.blocks:
        d.set(x, 3, z, "wood_shelf[facing=west]")
d.set(12, 1, 4, "water_cauldron[level=3]")
d.set(4, 1, 4, "hay_block[axis=y]")
d.set(5, 1, 3, "wood_log[axis=x]")
d.set(6, 1, 2, "wood_log[axis=x]")
d.set(6, 2, 2, "wood_log[axis=x]")
d.set(7, 1, 2, "wood_log[axis=x]")
d.loot(8, 1, 2, "pantry", "south")
for x, z in ((3, 4), (13, 10), (12, 11), (4, 3)):
    if (x, z) in rim(big):
        d.set(x, 4, z, BULB)
d.life(11, 1, 8, "copper_golem")
d.life(5, 1, 5, "copper_golem")

# ---------------------------------------------------------------------------- Flour

d.clear(11, 1, 11, 12, 2, 12)
for x, z in inner(small):
    if (x, z) not in inner(big):
        d.clear(x, 1, z, x, 3, z)
for x, z, tall in ((15, 12, 2), (15, 13, 3), (15, 14, 1), (14, 11, 2), (12, 15, 1)):
    d.box(x, 1, z, x, tall, z, "white_wool")
d.set(14, 1, 12, "white_wool_slab")
d.set(12, 2, 15, "composter[level=5]")
d.set(13, 4, 13, "ochre_froglight")
cellar(d, rounded(11, 11, 15, 15, 1), -3, -1)
cellar(d, rounded(7, 12, 9, 14, 0), -3, -1, BRICK, BRICK)
for x, z in ((15, 12), (15, 13), (15, 14)):
    table(d, x, -3, z)
    d.set(x, -2, z, "decorated_pot[facing=west]")
d.set(12, -3, 15, "honey_block")
d.set(11, -3, 14, "beehive[facing=east,honey_level=5]")
d.set(12, -3, 11, "barrel[facing=up]")
d.set(12, -2, 11, "brown_mushroom")
d.set(13, -3, 11, "barrel[facing=south]")
d.loot(14, -3, 11, "pantry", "south")
shaft(d, 14, 15, -3, "north")
d.set(13, 0, 13, BULB)
# Behind the cloth
d.set(10, -4, 13, BRICK)
d.box(10, -3, 13, 10, -2, 13, "air")
d.set(10, -3, 13, "brown_banner[rotation=12]")
d.loot(7, -3, 13, "vault", "east")
d.set(8, -3, 12, "candle[candles=2,lit=true]")
d.set(7, -3, 12, "barrel[facing=up]")
d.set(8, -3, 14, "brown_carpet")
d.set(7, -3, 14, "brown_carpet")
d.set(9, -3, 14, "decorated_pot[facing=north]")

# ---------------------------------------------------------------------------- Those who wait

for z in (11, 12, 13, 14):
    seat(d, 0, 1, z, "east")
for x in (1, 2, 3):
    seat(d, x, 1, 16, "north")
d.set(0, 1, 15, "barrel[facing=up]")
d.set(0, 2, 15, "potted_torchflower")
lamp(d, 0, 16)
d.set(1, 1, 13, "yellow_carpet")
put(d, 16, 1, 16, LEAVES)
put(d, 16, 1, 9, BLOOM)
put(d, 16, 1, 8, LEAVES)
put(d, 15, 1, 9, LEAVES)

# Green on the shoulders
for x, z, n in ((1, 5, 3), (2, 3, 2), (15, 5, 3), (14, 10, 2), (5, 0, 3), (11, 0, 3), (4, 13, 0), (15, 9, 3)):
    if n and d.get(x, 4, z) is None:
        d.set(x, 5, z, BLOOM if (x + z) % 3 else LEAVES) if d.get(x, 5, z) is None else None
        hang(d, x, 4, z, n)
d.save()
