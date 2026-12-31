"""Ten who were equal, almost, met here to judge each other at night. From above it is a crown.

  Outside  ten private stairs around the wall like the blades of a wheel, each with a private door underneath
  Ring     ten seats under ten tall petals. The one in the north is of metal, higher than the others, and holds a tablet
  Court    a great bull, which carries the pillar of red-gold metal on its shoulders
  Rooms    under each seat a place for its owner's dark blue robe. One robe is gone
  Below    the round pen of sand, with the staves and nooses it was hunted with; and a way up that only the bull knows
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../monuments"))
from kit import Design, slab, stairs
from sculpt import ball, blend, carve, curve, egg, limb, np, union

S = 27
d = Design("house_of_ten", "House of the ten", type="inner", size=S, world="deep")
C, M = 13, 13.5
COPPER, METAL, CARVED = "waxed_cut_copper", "waxed_copper_block", "waxed_chiseled_copper"
LIGHT, PEARL = "sea_lantern", "pearlescent_froglight"
DARK = "polished_blackstone"
COURT, WALL, STAIR = 6.5, 10.7, 13.35                              # Radii
DECK = 5                                                           # The floor on which the seats stand
FIRST = 5                                                          # The seat in the north


def polar(x, z):
    """Distance from the middle, and the angle in turns: 0 is south, a quarter is east."""
    return np.hypot(x - M, z - M), (np.arctan2(x - M, z - M) / (2 * np.pi)) % 1


def spot(r, turn):
    return int(math.floor(M + r * math.sin(turn * 2 * math.pi))), int(math.floor(M + r * math.cos(turn * 2 * math.pi)))


def sector(turn):
    """Whose part this is, and how far through it: a half is in front of the seat."""
    return np.floor(turn * 10 + .5).astype(int) % 10, (turn * 10 + .5) % 1


def cell(x, z):
    r, turn = polar(np.array(x + .5), np.array(z + .5))
    who, through = sector(turn)
    return float(r), int(who), float(through)


# ---------------------------------------------------------------------------- Stairs, ring and petals

def blades(x, y, z):
    r, turn = polar(x, z)
    _, s = sector(turn)
    top = 1 + 5 * np.minimum(s / .74, 1)
    return np.maximum.reduce([WALL - .4 - r, r - STAIR, y - top, top - 1.25 - y])


def petals(first):
    def field(x, y, z):
        r, turn = polar(x, z)
        who, s = sector(turn)
        off = (s - .5) / 10 * 2 * np.pi
        u, v = r * np.cos(off), r * np.sin(off)
        tall = 23.0 if first else 17.2
        h = (y - 6) / (tall - 6)                                   # 0 at the foot, 1 at the tip
        if first:                                                  # This one bends over the court, the others open like a crown
            bow, half = np.interp(h, (0, .2, .45, .65, .85, 1), (9.7, 10.4, 10.7, 9.9, 7.9, 5.2)), np.interp(h, (0, .12, .35, .55, .8, 1), (1.5, 2.1, 2.5, 2.2, 1.2, .4))
        else:
            bow, half = np.interp(h, (0, .4, .7, 1), (9.8, 9.9, 10.4, 11.6)), np.interp(h, (0, .15, .45, 1), (1.7, 1.95, 1.7, .35))
        thick = np.interp(h, (0, .5, .7, 1), (.62, .62, .7, .75))
        return np.maximum.reduce([np.abs(u - bow) - thick, np.abs(v) - half, 5.5 - y, y - tall, np.where((who == FIRST) == first, -1., 1.)])
    return field


carve(d, [(blades, "trim"), (petals(False), "wall"), (petals(True), "roof")], 1, 26, only_full=("wall",))

for x in range(S):
    for z in range(S):
        r, who, s = cell(x, z)
        d.set(x, 0, z, METAL if 4.9 < r < 5.7 else "floor" if r < WALL else "paving_2" if s < .12 else "paving")
        if r <= WALL:
            if r > COURT:
                d.set(x, DECK, z, "trim" if r < COURT + .9 else "floor")
            if r > WALL - 1.05:
                d.box(x, 1, z, x, DECK - 1, z, "wall")
        elif r < WALL + .8 and s < .5:
            d.set(x, 1, z, "accent") if d.get(x, 1, z) is None else None
for k in range(10):
    for i in range(12):                                            # Walls between the rooms, with a pier towards the court
        x, z = spot(COURT + .4 + i * .3, (k + .5) / 10)
        d.box(x, 1, z, x, DECK - 1, z, "wall" if i > 2 else "trim")
    for i in range(9):                                             # The door under the top of each stair
        for r in (9.8, 10.3, 10.8, 11.3):
            x, z = spot(r, (k - .5 + .64 + i * .035) / 10)
            for y in (1, 2, 3):
                d.clear(x, y, z, x, y, z)

# ---------------------------------------------------------------------------- The bull and the pillar

Z = 12.4                                                           # The middle of its body
flesh = blend(1.0, egg((M, 7.0, Z - 1.2), (2.35, 2.1, 3.8)), ball((M, 7.9, Z + 1.8), 2.65), ball((M, 7.2, Z - 3.4), 2.1),
              limb((M, 8.4, Z + 2.8), (M, 9.0, Z + 4.6), 1.9, 1.35))
head = union(limb((M, 9.2, Z + 4.9), (M, 7.6, Z + 6.6), 1.45, 1.0), limb((M - 2.5, 9.2, Z + 3.7), (M + 2.5, 9.2, Z + 3.7), .45))
muzzle = limb((M, 7.5, Z + 6.6), (M, 7.0, Z + 7.1), .95, .8)
legs = union(*(limb((M + sx * 1.6, 6, Z + z0), (M + sx * 1.75, 2.4, Z + z1), 1.05, .7) for sx in (-1, 1) for z0, z1 in ((2.4, 2.9), (-3.4, -3.9))))
hooves = lambda x, y, z: np.maximum(legs(x, y, z), y - 3.6)
tail = curve([(M, 8.4, Z - 5.0), (M + .3, 7.4, Z - 5.7), (M + .3, 5.6, Z - 5.7), (M + .2, 4.3, Z - 5.4)], [.5, .45, .45, .6])
horns = union(*(curve([(M + sx * 1.0, 10.1, Z + 4.9), (M + sx * 2.8, 10.4, Z + 5.1), (M + sx * 4.1, 11.6, Z + 5.4), (M + sx * 3.9, 13.6, Z + 5.4)], [.7, .65, .55, .35]) for sx in (-1, 1)))
carve(d, [(union(flesh, head, legs, tail), DARK), (muzzle, "polished_andesite"), (hooves, COPPER), (horns, COPPER)], 2, 14)
for x in range(9, 18):                                             # What it stands on
    for z in range(6, 20):
        k = ((x + .5 - M) / 3.6) ** 2 + ((z + .5 - Z) / 5.6) ** 2
        if k <= 1:
            d.set(x, 1, z, "accent")
            d.set(x, 2, z, "trim") if d.get(x, 2, z) is None or k < .8 else None
for x in (12, 14):
    d.set(x, 9, 17, PEARL)
d.box(12, 9, 12, 14, 20, 14, lambda x, y, z: CARVED if y in (12, 15, 18) else METAL if x == C or z == C else COPPER)
d.box(C, 21, C, C, 21, C, "amethyst_block")
d.set(C, 22, C, "amethyst_cluster[facing=up]")

for x in range(12, 15):                                            # The bull is hollow
    for z in range(9, 15):
        for y in range(6, 8):
            if all(d.get(x + a, y + b, z + c) is not None for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))) or x == C:
                hole = (x, y, z)
                d.blocks[hole] = "hollow"
for at in [at for at, block in d.blocks.items() if block == "hollow"]:
    del d.blocks[at]
for x in range(12, 15):                                            # The pillar goes on below the belly, and is hollow there
    for z in range(12, 15):
        d.box(x, 1, z, x, 5, z, CARVED if x == C or z == C else COPPER)
d.clear(C, 1, C, C, 5, C)
d.set(C, 5, 10, DARK)
d.loot(C, 6, 10, "vault", "south")

# ---------------------------------------------------------------------------- Seats

def outwards(x, z):
    dx, dz = x + .5 - M, z + .5 - M
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


for k in range(10):
    x, z = spot(8.3, k / 10)
    back = outwards(x, z)
    first = k == FIRST
    d.set(x, DECK + 1, z, stairs("waxed_cut_copper" if first else "trim", back))
    for side_ in (-1, 1):                                          # What the arms rest on
        a, b = spot(8.35, k / 10 + side_ * .0235)
        if (a, b) != (x, z):
            d.set(a, DECK + 1, b, METAL if first else "trim")
            if first:
                d.set(a, DECK + 2, b, "amethyst_cluster[facing=up]")
    a, b = spot(6.7, k / 10)
    d.set(a, DECK, b, LIGHT)
    a, b = spot(9.4, k / 10)
    if first:
        d.box(a, DECK + 1, b, a, DECK + 5, b, lambda x, y, z: "gold_block" if y == DECK + 3 else PEARL if y == DECK + 5 else CARVED)
    else:
        for y in (DECK + 2, DECK + 3):
            for r in (9.2, 9.6, 10):
                a, b = spot(r, k / 10)
                if d.get(a, y, b) == "wall":
                    d.set(a, y, b, "blue_concrete" if y == DECK + 2 else PEARL)
                    break
    tip = max(((y, x, z) for (x, y, z), block in d.blocks.items() if y > 13 and block in ("wall",) and cell(x, z)[1] == k), default=None)
    if tip and not first:
        d.set(tip[1], tip[0] + 1, tip[2], "end_rod[facing=up]")
d.set(C, 23, 8, "gold_block") if d.get(C, 22, 8) else None

# ---------------------------------------------------------------------------- The rooms for the robes

for k in range(10):
    for part, r in ((-.2, 9.3), (.02, 9.3)):
        x, z = spot(r, (k + part) / 10)
        if part < 0:                                               # The robe, on the wall beside the stair
            if k != 7:
                for y in (2, 3):
                    if d.get(x, y, z) is None:
                        d.set(x, y, z, "blue_wool")
            if d.get(x, 4, z) is None:
                d.set(x, 4, z, "waxed_copper_bars")
        elif d.get(x, 1, z) is None:
            d.set(x, 1, z, slab("trim") if k % 3 else "decorated_pot[facing=north]")
    x, z = spot(8.6, (k - .3) / 10)
    if d.get(x, 1, z) is None and k in (1, 4, 8):
        d.set(x, 1, z, "amethyst_cluster[facing=up]")
x, z = spot(9.2, (2 - .02) / 10)
d.loot(x, 1, z, "records", "west")

# ---------------------------------------------------------------------------- The pen

for x in range(S):
    for z in range(S):
        r, who, s = cell(x, z)
        if r > 9.6:
            continue
        for y in range(-12, 0):
            high = -3 if r < 7 else -4 if r < 8 else -5
            if y == -12:
                d.set(x, y, z, "foundation")
            elif r > 8.6 or y > high:
                d.set(x, y, z, "wall" if y > -9 else "accent")
            elif y == -11:
                d.set(x, y, z, "sand" if r < 6.6 else METAL if r < 7.5 else "floor")
            else:
                d.set(x, y, z, "water")
        if 7.5 < r < 8.6 and (s < .11 or s > .89):                 # Ten ribs
            d.box(x, -10, z, x, -4, z, "trim")
d.dig(C, -2, C, C, 0, C)
for x in (12, 13, 14):
    for z in (12, 13, 14):
        if (x, z) != (C, C):
            d.set(x, -2, z, COPPER)
            d.set(x, -1, z, COPPER)
for x1 in (7, 17):                                                 # Two ways down, on both sides of the bull
    d.dig(x1, -2, 11, x1 + 2, 0, 14)
for k in range(10):                                                # Staves, nooses, and what marked the hours
    x, z = spot(8.2, k / 10)
    kind = k % 3
    if kind == 0:
        for y in (-10, -9, -8):
            d.set(x, y, z, "waxed_lightning_rod[facing=up]")
        d.set(x, -7, z, "end_rod[facing=up]")
    elif kind == 1:
        d.box(x, -8, z, x, -5, z, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) == "water" else None)
        d.set(x, -9, z, "waxed_copper_bars")
    else:
        d.set(x, -10, z, "trim")
        d.set(x, -9, z, LIGHT)
for x, z, long in ((10, 9, 1), (16, 17, 2), (9, 16, 0), (17, 9, 1)):   # Nooses from the ceiling, over the sand
    d.box(x, -3 - long, z, x, -3, z, "iron_chain[axis=y]")
    for y in (-4 - long, -7 - long):
        d.box(x - 1, y, z, x + 1, y, z, "iron_chain[axis=x]")
    for dx in (-1, 1):
        d.box(x + dx, -6 - long, z, x + dx, -5 - long, z, "iron_chain[axis=y]")
x, z = spot(7.4, .3)
d.loot(x, -10, z, "armory", "west")
x, z = spot(7.6, .5)
d.set(x, -10, z, CARVED)
d.set(x - 1, -10, z, "trim")
d.set(x + 1, -10, z, "trim")
d.loot(x, -9, z, "temple", "south")
d.life(13, -7, 16, "guardian")

d.save()
