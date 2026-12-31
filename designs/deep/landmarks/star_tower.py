"""A tower for watching the stars and worshipping the sun, and the tallest thing on the inner ring.

  Outside  a ramp that starts far out on the ground, winds inwards like a shell and then up around the shaft, without a single support
  Head     a pointed dome that opened like an eye. Its two lids stand apart; a lens looks up through the sea between them
  Eye      a sun, with the paths of the planets hanging around it, and one more path outside, around the whole head
  Shaft    one tall hollow from the hall of the sun at the foot to a dry room, where the watcher slept by day
  Below    the well of night: a round black room under the hall, with the stars as they stood then
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../monuments"))
from kit import Design, family, neighbours, slab, split, stairs
from sculpt import ball, both, carve, frame, limb, np, ring, union

S = 27
d = Design("star_tower", "Star tower", type="inner", size=S, world="deep")
C, M = 13, 13.5                                                    # The middle block, and its middle
COPPER, METAL, GRATE = "waxed_cut_copper", "waxed_copper_block", "waxed_copper_grate"
LIGHT, PEARL = "sea_lantern", "pearlescent_froglight"
NIGHT = "black_concrete"
BED, HEAD = 18, 25                                                 # Floors of the dry room and of the eye
SUN = 31.5


def polar(x, z):
    """Distance from the middle, and the angle in turns: 0 is south, a quarter is east."""
    return np.hypot(x - M, z - M), (np.arctan2(x - M, z - M) / (2 * np.pi)) % 1


def spot(r, turn):
    """The block at this distance and angle."""
    return int(math.floor(M + r * math.sin(turn * 2 * math.pi))), int(math.floor(M + r * math.cos(turn * 2 * math.pi)))


# ---------------------------------------------------------------------------- The shell

BODY = ((0, 8.1), (1, 8.1), (3, 7.6), (4.5, 6.6), (6, 5.0), (7.5, 3.8), (10, 3.4), (17, 3.4), (18.5, 4.3), (20, 5.4), (22, 6.2), (25, 6.8), (28, 7.0), (31, 6.8), (34, 5.8), (37, 4.0), (39, 2.4), (41, .5))


def body(y):
    return np.interp(y, [h for h, _ in BODY], [r for _, r in BODY])


def shaft(x, y, z):
    return np.maximum(np.hypot(x - M, z - M) - body(y), y - HEAD - 1)


def hollow(x, y, z):
    """The room inside, all the way up."""
    return np.hypot(x - M, z - M) - body(y) + 1.15


def slit(x, y, z):
    """How far this is from the edge of the opening between the lids: negative in the opening."""
    lean = np.interp(y, (27, 34, 41), (0, .9, 2.4))
    gap = np.interp(y, (25.9, 26, 28, 31, 34, 37, 40), (0, 1.5, 2.6, 3.2, 2.9, 1.6, 0))
    return np.abs(x - M) - lean - gap, np.hypot(np.abs(x - M) - lean, z - M)


def lids(x, y, z):
    """The two halves of the dome, which lean away from each other."""
    edge, r = slit(x, y, z)
    return np.maximum.reduce([r - body(y), body(y) - 1.05 - r, -edge, HEAD + 1 - y, y - 41])


def rims(x, y, z):
    edge, _ = slit(x, y, z)
    return np.maximum(lids(x, y, z), edge - .75)


# The ramp: how far out it runs and how high it is after so many turns
START, TURNS, RISE = .07, 2.93, 8.55


def ramp_height(t):
    return 1 + RISE * t


def ramp_middle(t):
    return np.maximum(12.2 - 5.0 * t, np.maximum(6.9, body(ramp_height(t)) + 1.15))


def ramp(low, high, inner, outer):
    def field(x, y, z):
        r, turn = polar(x, z)
        result = np.full(x.shape, 9.0)
        for k in range(4):
            t = (turn - START) % 1 + k
            h, m = ramp_height(t), ramp_middle(t)
            result = np.minimum(result, np.maximum.reduce([m + inner - r, r - m - outer, h + low - y, y - h - high, t - TURNS]))
        return result
    return field


def lathe_seam(y1, y2, out=.25):
    return lambda x, y, z: np.maximum.reduce([np.hypot(x - M, z - M) - body(y) - out, y1 - y, y - y2])


def tilted(lean, towards):
    """The axes of a ring that leans this many degrees towards an angle in turns."""
    lean, towards = math.radians(lean), towards * 2 * math.pi
    a, b, c = frame(np.array((math.sin(lean) * math.sin(towards), math.cos(lean), math.sin(lean) * math.cos(towards))), (0, 0, 1))
    return b, a, c


def along(centre, radius, axes, turn):
    """A point on a ring, as a block."""
    p = np.array(centre) + radius * (axes[0] * math.cos(turn * 2 * math.pi) + axes[2] * math.sin(turn * 2 * math.pi))
    return tuple(int(math.floor(v)) for v in p)


def globe(cx, cy, cz, radius, block):
    reach = math.ceil(radius)
    for x in range(cx - reach, cx + reach + 1):
        for y in range(cy - reach, cy + reach + 1):
            for z in range(cz - reach, cz + reach + 1):
                if math.dist((x, y, z), (cx, cy, cz)) <= radius and 0 <= x < S and 0 <= z < S:
                    d.set(x, y, z, block)


FAR = tilted(17, .15)
middle = (M, 30.0, M)
arms = union(*(limb(np.array(middle) + FAR[2] * v * 6.6, np.array(middle) + FAR[2] * v * 11.5, .55) for v in (1, -1)))

carve(d, [(both(shaft, lambda *p: -hollow(*p)), "wall"), (lids, "roof"), (rims, "trim"), (ramp(-1.0, 0, -1.25, 1.25), "trim")], 1, 40, only_full=("wall",))
carve(d, [(ring(middle, 11.7, .56, FAR, wide=.58), "trim"), (arms, COPPER)], 22, 39, keep=True)
for at_turn, gem in ((.1, "amethyst_block"), (.34, PEARL), (.6, "blue_ice"), (.85, METAL)):
    x, y, z = along(middle, 11.7, FAR, at_turn)
    globe(x, y, z, 1.5, gem)
for x in (10, 16):                                                 # The tips of the lids
    d.set(x, 40, C, "gold_block")

# Light that climbs the shaft between the turns of the ramp, and lamps in the edge of the ramp
for i in range(46):
    y = 8 + i / 4.2
    x, z = spot(3.0, (y - 1) / RISE + START + .5)
    if d.get(x, int(y), z) == "wall":
        d.set(x, int(y), z, LIGHT)
for i in range(3, 36):
    t = i / 12.2
    x, z = spot(ramp_middle(t) + .75, t + START)
    for y in range(int(ramp_height(t)), int(ramp_height(t)) - 2, -1):
        if (d.get(x, y, z) or "").startswith("trim"):
            d.set(x, y, z, PEARL)
            break

# ---------------------------------------------------------------------------- The ground and the hall of the sun

for x in range(S):
    for z in range(S):
        r, t = polar(np.array(float(x) + .5), np.array(float(z) + .5))
        ray = abs((t * 16 + .5) % 1 - .5) * 2 * math.pi * r / 16   # How far it is to the nearest of sixteen rays
        if r > 8.1:
            d.set(x, 0, z, "paving_2" if ray < .6 or abs(r - 12.9) < .55 else "paving")
        elif r > 6.9:
            d.set(x, 0, z, "foundation")
        elif r > 6:
            d.set(x, 0, z, "accent")
        elif r > 3.2:
            d.set(x, 0, z, METAL if ray < .62 else "floor")
        elif r > 1.6:
            d.set(x, 0, z, PEARL if (x + z) % 2 else "waxed_chiseled_copper")

for z, out in ((20, 1), (6, -1)):                                  # Two doors, each under a hood
    d.clear(12, 1, z - 1, 14, 3, z + 1)
    d.clear(12, 1, z + out, 14, 3, z + 2 * out)
    side = "north" if out > 0 else "south"
    d.box(11, 1, z + out, 11, 3, z + out, "trim")
    d.box(15, 1, z + out, 15, 3, z + out, "trim")
    d.box(11, 4, z + out, 15, 4, z + out, "trim")
    d.box(12, 4, z + 2 * out, 14, 4, z + 2 * out, stairs("trim", side, top=True))
    d.box(12, 5, z + out, 14, 5, z + out, stairs("trim", side))
    d.set(13, 4, z + out, LIGHT)

for t in (.125, .375, .625, .875):                                 # Crystals in sockets, where the hall is lowest
    x, z = spot(5.3, t)
    d.set(x, 1, z, METAL)
    d.set(x, 2, z, "amethyst_block")
    d.set(x, 3, z, "amethyst_cluster[facing=up]")
for t in np.arange(0, 1, .02):                                     # A round bench, open towards the doors and the altar
    if min(abs(t - .5), t, 1 - t) > .07 and min(abs(t - .25), abs(t - .75)) > .05 and min(abs(t % .25 - .125), 1) > .035:
        x, z = spot(5.9, t)
        if d.get(x, 1, z) is None:
            d.set(x, 1, z, slab("trim"))
for x, face in ((7, "east"), (19, "west")):                        # Two altars: the rising sun and the setting one
    d.box(x, 1, 12, x, 1, 14, "waxed_chiseled_copper")
    d.set(x, 2, C, PEARL if x > C else "orange_stained_glass")
    d.set(x, 2, 12, "end_rod[facing=up]")
    d.set(x, 2, 14, "end_rod[facing=up]")
d.loot(18, 1, 11, "temple", "west")

# ---------------------------------------------------------------------------- The well of night

for x in range(S):
    for z in range(S):
        for y in range(-12, 0):
            r = math.sqrt(((x - C) / 8.2) ** 2 + ((z - C) / 8.2) ** 2 + ((y + 6.5) / 6.2) ** 2)
            well = math.hypot(x - C, z - C)
            if r <= .84 or well < 1.5 and y > -4:
                d.set(x, y, z, "water")
            elif r <= 1.02 or well < 2.9 and y > -4:
                d.set(x, y, z, NIGHT)
d.dig(C - 1, -3, C - 1, C + 1, 0, C + 1)

# Stars, and a moon that hides something on its dark side
STARS = [(t, h) for t in np.arange(0, 1, .0625) for h in (-9, -7, -5)]
for i, (t, h) in enumerate(STARS):
    t += d.random.uniform(-.025, .025)
    h += d.random.choice((-1, 0, 0, 1))
    r = 8.0 * math.sqrt(1 - min(.95, ((h + 6.5) / 6.2) ** 2))
    x, z = spot(r - .1, t)
    for back in range(3):                                          # The first black block outwards
        px, pz = spot(r - 1 + back * .7, t)
        if d.get(px, h, pz) == NIGHT:
            d.set(px, h, pz, (LIGHT, "smooth_quartz", PEARL, "calcite", "amethyst_block")[i % 5])
            break
for x in range(S):                                                 # The floor: circles in circles
    for z in range(S):
        r = math.hypot(x - C, z - C)
        if d.get(x, -12, z) == "water" or d.get(x, -11, z) == "water":
            d.set(x, -12, z, METAL if 3.6 < r < 4.5 else LIGHT if r < .5 else "tinted_glass" if r < 2.5 else NIGHT)
globe(9, -8, 9, 2.3, "calcite")
globe(9, -8, 9, 1.5, "water")
d.loot(9, -9, 9, "vault", "north")
d.clear(9, -8, 6, 9, -7, 7)
d.dig(8, -9, 7, 9, -7, 7)
d.set(9, -9, 10, LIGHT)
d.box(9, -5, 9, 9, -2, 9, lambda x, y, z: "iron_chain[axis=y]" if d.get(x, y, z) == "water" else None)
d.life(15, -7, 15, "guardian")
for x, z in ((13, 17), (17, 13)):                                  # Where one lay on one's back to look
    d.set(x, -11, z, stairs("trim", "south" if z > x else "east"))
    d.set(x + (z < x), -11, z + (z > x), slab("trim"))

# ---------------------------------------------------------------------------- The dry room of the watcher

ROOM = 6
for x in range(S):
    for z in range(S):
        r = math.hypot(x + .5 - M, z + .5 - M)
        if r <= body(BED + 1) - .3:
            d.set(x, BED, z, "smooth_quartz" if r < 4 else "wall")
        for y in range(BED + 1, HEAD - 1):
            if r < min(body(y + .5) - 1.15, 4.75):
                d.set(x, y, z, "air")
        if r <= body(HEAD) - .9:
            d.set(x, HEAD - 1, z, "blue_concrete" if d.get(x, HEAD - 2, z) == "air" else "wall")
            d.set(x, HEAD, z, METAL if 2.6 < r < 3.5 or r < .5 else "accent" if r > 5 else "floor")
for x in range(C - 1, C + 2):                                      # The shaft ends in a round pool in the floor
    for z in range(C - 1, C + 2):
        if x == C or z == C:
            d.dig(x, BED, z, x, BED, z)
            d.set(x, BED, z, "water")
        else:
            d.set(x, BED, z, METAL)
air = [at for at, block in d.blocks.items() if block == "air"]
for at in air:                                                     # No air may touch the sea
    for beside in neighbours(at)[:5]:
        block = d.get(*beside)
        if block is None or block != "air" and family(split(block)[0]) != "full":
            d.set(*beside, "wall")
for x, z in ((8, 13), (18, 13)):                                   # Two round windows
    for dz, y in ((0, 21), (0, 22), (-1, 21), (1, 21), (-1, 22), (1, 22)):
        for px in range(x - 2, x + 3):
            if d.get(px, y, z + dz) == "wall" and abs(px - C) > 3:
                d.set(px, y, z + dz, "light_blue_stained_glass")
for x, y, z in ((11, 24, 11), (15, 24, 15), (14, 24, 10), (10, 24, 14), (16, 24, 12), (12, 24, 16)):
    d.set(x, y, z, PEARL)                                          # A painted night over the bed
FLOOR = BED + 1


def furnish(x, z, block, y=FLOOR):
    if d.get(x, y, z) != "air":
        raise SystemExit(f"nothing stands at {x},{y},{z}: {d.get(x, y, z)}")
    d.set(x, y, z, block)


d.bed(12, FLOOR, 10, "west", "blue")
furnish(14, 10, "cartography_table")
furnish(15, 10, "lectern[facing=south,has_book=true]")
furnish(13, 10, "warped_slab[type=top]")
furnish(13, 10, "candle[candles=3,lit=true]", FLOOR + 1)
for x, z, block in ((16, 12, "bookshelf"), (16, 13, "bookshelf"), (16, 14, "bookshelf")):
    furnish(x, z, block)
furnish(16, 13, "candle[candles=4,lit=true]", FLOOR + 1)
furnish(16, 12, "potted_fern", FLOOR + 1)
furnish(16, 14, "decorated_pot[facing=west]", FLOOR + 1)
d.loot(10, FLOOR, 14, "records", "east")
furnish(10, 13, "moss_block")
furnish(10, 13, "flowering_azalea", FLOOR + 1)
furnish(12, 16, stairs("warped", "south"))
furnish(13, 16, "warped_trapdoor[facing=north,half=top,open=false]")
furnish(13, 16, "candle[candles=1,lit=true]", FLOOR + 1)
furnish(14, 16, stairs("warped", "south"))
for x in range(9, 18):
    for z in range(9, 18):
        if d.get(x, FLOOR, z) == "air" and max(abs(x - C), abs(z - C)) == 2 and d.get(x, BED, z) not in ("water",):
            d.set(x, FLOOR, z, "light_blue_carpet")

# ---------------------------------------------------------------------------- The eye

NEAR, SECOND = tilted(24, .35), tilted(32, .8)
heart = (M, SUN, M)
carve(d, [(ring(heart, 4.7, .42, NEAR, wide=.42), "smooth_quartz"), (ring(heart, 3.0, .42, SECOND, wide=.42), "waxed_oxidized_cut_copper")], HEAD + 1, 38, keep=True)
globe(C, 31, C, 1.5, PEARL)
d.box(C, 33, C, C, 34, C, "iron_chain[axis=y]")
for radius, axes, at_turn, gem in ((4.7, NEAR, .1, "blue_ice"), (4.7, NEAR, .62, "amethyst_block"), (3.0, SECOND, .9, "waxed_chiseled_copper")):
    d.set(*along(heart, radius, axes, at_turn), gem)
for x in range(6, 21):                                             # The lens, in a ring that both lids hold
    for z in range(6, 21):
        r = math.hypot(x - C, z - C)
        if r <= 1.5:
            d.set(x, 35, z, "light_blue_stained_glass" if r else LIGHT)
            d.set(x, 37, z, "light_blue_stained_glass")
        if r <= 2.9:
            d.set(x, 36, z, "light_blue_stained_glass" if r > .5 else "white_stained_glass")
        elif r <= 3.85:
            d.set(x, 36, z, METAL)
for turn_ in (.16, .5, .84):                                       # Three couches for looking up
    x, z = spot(4.6, turn_)
    face = "south" if turn_ in (.16, .84) else "north"
    dz = 1 if face == "south" else -1
    d.set(x, HEAD + 1, z, stairs("trim", face))
    d.set(x, HEAD + 1, z - dz, slab("trim"))
for z in (11, 12, 14, 15):                                         # The desk from which it was steered
    d.set(8, HEAD + 1, z, "waxed_chiseled_copper" if z in (12, 14) else METAL)
    d.set(8, HEAD + 2, z, "end_rod[facing=up]" if z in (11, 15) else "amethyst_cluster[facing=up]")
d.loot(18, HEAD + 1, C, "workshop", "west")
d.life(13, 28, 9, "guardian")

d.save()
