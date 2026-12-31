import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import Design, stairs, slab, log
from deep.crystal import Crystal
from sculpt import ring, carve, frame, limb, curve, union, minus, ball

# A station that took in the power of the great crystal and passed it on without a wire. A horn of seamless stone, its mouth on the ground, rises
# into a mast. Three rings hang around it and touch nothing, and the crystals on them all point the same way: to the middle of the city.
# Four coils stand around it. One has burst.
S = 35
C = 17
d = Design("power_relay", "Relay", type="outer", size=S, world="deep")
GLOW, RIM, PANE = "sea_lantern", "pearlescent_froglight[axis=y]", "light_blue_stained_glass"
HORN = [(0, 13.0), (1, 12.3), (2, 11.5), (3, 10.8), (4, 10.2), (6, 9.2), (8, 8.4), (10, 7.7), (12, 7.0), (14, 6.4)]
# Above that only radii whose circles come out round in blocks: (up to this layer, radius)
MAST = [(15, 6.1), (17, 5.4), (20, 5.1), (22, 4.5), (25, 4.3), (28, 3.7), (34, 3.2)]
AIM = -1  # the crystals point to the back of the plot, away from the street; 1 turns them to the front
GALLERY, WATCH, LOFT, TOP = 8, 22, 28, 34


def horn(y):
    for (a, ra), (b, rb) in zip(HORN, HORN[1:]):
        if a <= y <= b:
            return ra + (rb - ra) * (y - a) / (b - a)
    return next(r for top, r in MAST if y <= top)


def disc(r, inner=-1.0, x=C, z=C):
    return [(a, b) for a in range(S) for b in range(S) if inner < math.hypot(a - x, b - z) <= r]


def angle(x, z):
    """Degrees clockwise from the north."""
    return math.degrees(math.atan2(x - C, C - z)) % 360


# ---- The ground: rings within rings, and veins of metal from the coils to the horn
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        a, b = abs(x - C), abs(z - C)
        block = "paving"
        if r <= 12:
            block = "floor" if r > 5 else "paving_2"
        elif 13.4 < r <= 14.4:
            block = GLOW if (x * 3 + z * 5) % 4 == 0 else "paving_2"
        elif r > 17.6:
            block = "cobbles"
        if abs(a - b) <= 1 and 4 < r and a < 13:
            block = "roof" if a != b else RIM if a % 3 == 0 else "waxed_chiseled_copper"
        elif min(a, b) <= 2 and r > 12:
            block = "paving_2"
        d.set(x, 0, z, block)

# ---- The horn, thick enough to be tight where it is flat
for y in range(1, TOP + 1):
    out, up = horn(y), horn(y + 1) if y < TOP else 0
    for x, z in disc(out, min(out, up) - 1.0 if y < TOP else -1):
        far = angle(x, z)
        line = min(abs((far - k * 45 + 180) % 360 - 180) * math.pi / 180 * out for k in range(8))
        if y in (13, 22, 30):
            block = RIM  # what holds the rings up, if anything does
        elif GALLERY + 2 <= y <= GALLERY + 3 and line > 1.3:
            block = PANE
        elif (x == C or z == C) and y > 6:
            block = "roof"
        else:
            block = "wall"
        d.set(x, y, z, block)

# Four ways in
for turn in range(4):
    for y in range(1, 6):
        for off in range(-3, 4):
            for along in range(5, 14):
                x, z = [(off, along), (-along, off), (-off, -along), (along, -off)][turn]
                wide = 2 if y < 4 else 1 if y == 4 else 0
                if abs(off) <= wide:
                    d.clear(C + x, y, C + z, C + x, y, C + z)

# ---- The rings and their crystals
M = C + .5
hoops = []
for height, radius, thick, lean, way in ((15.5, 12.0, .95, 9, 20), (23.5, 9.0, .85, -11, 80), (31.0, 6.4, .75, 13, 140)):
    a, w = math.radians(lean), math.radians(way)
    up = (math.sin(a) * math.cos(w), math.cos(a), math.sin(a) * math.sin(w))
    ahead, high, side = frame((0, up[2], -up[1]), up)
    hoops.append((height, radius, up, ring((M, height, M), radius, thick, (ahead, high, side), wide=.6)))
carve(d, [(hoop, "roof") for _, _, _, hoop in hoops], 9, 38, keep=True)


def on_hoop(i, bearing):
    """The block on this ring that lies in this direction, clockwise from the north."""
    height, radius, up, _ = hoops[i]
    dx, dz = radius * math.sin(math.radians(bearing)), -radius * math.cos(math.radians(bearing))
    return M + dx - .5, height - (up[0] * dx + up[2] * dz) / up[1] - .5, M + dz - .5


for i, count in ((0, 12), (1, 8), (2, 6)):
    for k in range(count):
        d.set(*(round(p) for p in on_hoop(i, (k + .5) * 360 / count)), GLOW)
for i, bearing, length, radius in ((0, 0, 5.4, 1.5), (0, 38, 6.5, 1.3), (0, -38, 6.5, 1.3), (1, 0, 7.5, 1.6), (2, 0, 7, 1.4)):
    x, y, z = on_hoop(i, bearing if AIM < 0 else 180 - bearing)
    x, y = round(x), round(y)
    lance = Crystal((x, y, z - AIM * 1.5), (x, y, z + AIM * length), radius, point=length * .75, sides=6, turn=30)
    lance.draw(d, ["amethyst_block", "purple_stained_glass", "magenta_stained_glass"], core=GLOW)

# ---- The crystal at the top, in a socket with four prongs
Crystal((C, TOP - 1, C), (C, 41.4, C), 1.7, point=5.5, turn=0).draw(d, [PANE, "white_stained_glass", "cyan_stained_glass"], low=TOP + 1, high=40, core=GLOW)
for x, z in disc(3.2, 2.3):
    d.set(x, TOP + 1, z, slab("roof"))
for x, z in ((C - 3, C), (C + 3, C), (C, C - 3), (C, C + 3)):
    d.box(x, TOP + 1, z, x, TOP + 2, z, "roof")

# ---- The coils
COIL = "waxed_cut_copper"


def coil(x, z, windings, turned=0.0):
    for a, b in disc(4.3, x=x, z=z):
        d.set(a, 1, b, "trim" if math.hypot(a - x, b - z) < 3.4 else slab("trim"))
    # The wire is one block thick and climbs two in a turn, by halves
    for a, b in disc(3.4, 2.3, x, z):
        low = 2 + (math.atan2(b - z, a - x) / math.tau * 2 + turned) % 2
        while low + 1 <= windings + 1.3:
            halves = round(low * 2)
            if halves % 2 == 0:
                d.set(a, halves // 2, b, COIL)
            else:
                d.set(a, halves // 2, b, slab(COIL, top=True))
                d.set(a, halves // 2 + 1, b, slab(COIL))
            low += 2
    for y in range(2, windings + 1):
        for a, b in disc(1.1, x=x, z=z):
            d.set(a, y, b, GLOW if (a, b) == (x, z) else "amethyst_block" if y % 3 else "purple_stained_glass")


for k, (x, z) in enumerate(((5, 5), (29, 5), (5, 29))):
    coil(x, z, 11, k * .6)
    for a, b in disc(3.4, x=x, z=z):
        d.set(a, 12, b, "trim")
    for a, b in disc(2.3, x=x, z=z):
        d.set(a, 13, b, GLOW if math.hypot(a - x, b - z) < 1.1 else slab("roof"))
    d.set(x, 14, z, "end_rod[facing=up]")

# The one that burst: its core has snapped, its windings have sprung open, and crystal grows wild where the power ran into the ground
BX, BZ = 29, 29
coil(BX, BZ, 4, 0)
d.set(BX, 5, BZ, "amethyst_block")
d.set(BX + 1, 5, BZ, "amethyst_cluster[facing=up]")
sprung = [curve([(BX + .5, 4.6, BZ + 3.5), (26, 8, 33.6), (22.5, 11, 34), (20.5, 8.5, 32.5), (22.5, 5.5, 31.5)], [.62] * 5),
          curve([(BX + 3.5, 4.6, BZ + .5), (33.6, 9, 26), (34, 12.5, 22), (32.5, 10, 19.5), (31.5, 6.5, 21.5)], [.62] * 5),
          curve([(BX + 2.6, 5, BZ + 2.6), (33.2, 10, 33.2), (31.5, 15.5, 33.8), (27.5, 17, 31.5), (27, 13.5, 29.5)], [.62] * 5),
          curve([(BX - 1.8, 4.6, BZ - 1.8), (25.5, 7.5, 27.5), (25.5, 10.5, 30.5), (28.2, 9, 32)], [.62] * 4)]
carve(d, [(union(*sprung), COIL)], 4, 20, keep=True)
for x, z in disc(7.5, x=BX, z=BZ):
    far = math.hypot(x - BX, z - BZ)
    if z < S - 1 and far > 4.4 and d.random.random() < 1.15 - far / 7.5:
        d.set(x, 0, z, d.random.choice(["smooth_basalt", "smooth_basalt", "crying_obsidian", "amethyst_block"]))
        if d.random.random() < .22 and d.get(x, 1, z) is None:
            d.set(x, 1, z, d.random.choice(["small", "medium", "large"]) + "_amethyst_bud[facing=up]")
for foot, tip, radius in (((23.5, 0, 28.5), (21.5, 5, 26.5), 1.0), ((32, 0, 23), (33.6, 4, 21), .9), ((24.5, 0, 33), (22.8, 3.2, 33.6), .8)):
    Crystal(foot, tip, radius, point=2.6).draw(d, ["amethyst_block", "purple_stained_glass", "magenta_stained_glass"])

# ---- Inside: the hall is open all the way up. A crystal hangs down the throat of the horn, over a well that caught its light
drop = Crystal((C, WATCH - 1, C), (C, 4, C), 2.1, point=8, foot_radius=1.2, turn=0)
drop.draw(d, [PANE, "white_stained_glass", "amethyst_block"], low=4, high=WATCH - 1, core=GLOW)
for y in range(-5, 1):
    for x, z in disc(5.1):
        far = math.hypot(x - C, z - C)
        if y == -5:
            d.set(x, y, z, GLOW if far < 1.1 else "amethyst_block" if far < 2.3 else "waxed_copper_block")
        elif far <= 3.7:
            d.dig(x, y, z, x, y, z)
        else:
            d.set(x, y, z, "roof" if y == 0 else RIM if y == -2 else "wall")

# The gallery, a floor around the throat with the windows at its back
for x, z in disc(horn(GALLERY) - .9, 3.9):
    far = math.hypot(x - C, z - C)
    d.set(x, GALLERY, z, "floor" if far > 4.7 else "trim")
    if far <= 4.7:
        d.set(x, GALLERY + 1, z, RIM if x == C or z == C else "trim_wall")

# Two stairs wind up to it along the wall
def bend(x, z, start):
    return (angle(x, z) - start) % 360 / 115 * 8


for start in (110, 290):
    for x, z in disc(10.5, 4.0):
        h = bend(x, z, start)
        if h <= 8:
            out = horn(h + 2.5) - 1
            if out - 2.4 < math.hypot(x - C, z - C) <= out:
                halves = round(h * 2) + 2
                if 9.5 < halves < 16.2:
                    d.clear(x, GALLERY, z, x, GALLERY, z)
                d.set(x, (halves - 1) // 2, z, slab("trim", top=halves % 2 == 0))

# Desks under the windows, for the ones who watched over the rings
inner = horn(GALLERY + 1) - 1
for x, z in disc(inner, 4.9):
    r, at = math.hypot(x - C, z - C), angle(x, z)
    if d.get(x, GALLERY + 1, z) is not None or not any(low < at < high for low, high in ((52, 158), (232, 338))):
        continue
    ahead = max((("north", C - z), ("south", z - C), ("east", x - C), ("west", C - x)), key=lambda each: each[1])[0]
    k = int(at / 9)
    if r > inner - 1.05:
        d.set(x, GALLERY + 1, z, ("waxed_chiseled_copper", "waxed_copper_bulb[lit=true]", "waxed_copper_grate", "roof")[k % 4])
        if k % 4 in (0, 3):
            d.set(x, GALLERY + 2, z, "amethyst_cluster[facing=up]" if k % 4 == 0 else "cyan_stained_glass_pane")
    elif r > inner - 2.0 and k % 3 == 0:
        d.set(x, GALLERY + 1, z, stairs("wood", ahead))
d.loot(C + 4, GALLERY + 1, C + 4, "records", "north")

# What the coils sent in was gathered in four crystals around the hall
for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    x, z = C + 5 * sx, C + 5 * sz
    for a, b in disc(1.5, x=x, z=z):
        d.set(a, 1, b, "roof" if (a, b) == (x, z) else slab("roof"))
    if k < 3:
        Crystal((x, 1, z), (x + .8 * sx, 7, z + .6 * sz), .9, point=3).draw(d, [PANE, "amethyst_block", "white_stained_glass"], low=2, high=6)
        d.set(x, 2, z, GLOW)
    else:
        # The one that belongs to the burst coil has gone out, and lies in pieces
        d.set(x, 2, z, "amethyst_cluster[facing=up]")
        d.set(x + 2, 1, z - 1, "amethyst_block")
        d.set(x + 1, 1, z + 1, "large_amethyst_bud[facing=up]")

# ---- Under the floor: a passage from the well to the store
d.box(12, -6, 22, 22, -1, 30, lambda x, y, z: "floor" if y == -6 else "trim" if x in (12, 22) or z in (22, 30) else "wall")
d.dig(13, -5, 23, 21, -2, 29)
d.box(15, -5, 20, 19, -2, 22, lambda x, y, z: "roof" if y in (-5, -2) or x in (15, 19) else None)
d.dig(16, -4, 20, 18, -3, 23)
d.box(16, -5, 21, 18, -5, 22, "floor")
d.box(C, -6, 23, C, -6, 29, RIM)
for x in (13, 21):
    for z in (24, 26, 28):
        d.set(x, -5, z, "roof")
        d.set(x, -4, z, "amethyst_cluster[facing=up]" if z != 26 else "amethyst_block")
        d.set(x, -3, z, "trim" if z == 26 else None)
# A lance like those on the rings, on trestles, waiting to be fitted
for z in (25, 28):
    d.set(C - 2, -5, z, "trim_wall")
Crystal((C - 2, -4, 29), (C - 2, -4, 22.5), .8, point=3).draw(d, ["amethyst_block", "purple_stained_glass", "magenta_stained_glass"], low=-4, high=-4)
# Spools of wire
for z in (25, 27):
    d.set(C + 2, -5, z, log("waxed_copper_chain", "y"))
    d.set(C + 2, -5, z, COIL)
    d.set(C + 2, -4, z, slab(COIL))
d.loot(C + 2, -5, 29, "workshop", "north")
d.set(C + 3, -5, 29, "barrel[facing=up]")

# ---- The top of the mast, where the air has stayed. The way in is a hole in the floor behind the hanging crystal
room = lambda y: disc(min(horn(y), horn(y + 1)) - 1.0)
for y in (WATCH, LOFT):
    for x, z in disc(horn(y) - .9):
        d.set(x, y, z, "floor")
for y in [*range(WATCH + 1, LOFT), *range(LOFT + 1, TOP)]:
    for x, z in room(y):
        d.set(x, y, z, "air")
d.clear(C - 3, WATCH, C, C - 2, WATCH, C + 1)
d.set(C, LOFT, C, "waxed_copper_bulb[lit=true]")
d.set(C, TOP, C, "cyan_stained_glass")
d.box(C, 24, C - 4, C, 25, C - 4, PANE)
d.box(C + 3, WATCH + 1, C, C + 3, LOFT - 1, C, "roof")
d.box(C + 2, WATCH + 1, C, C + 2, LOFT, C, "ladder[facing=west]")
# Whoever had the watch slept, ate and waited here, and saw through one window where the crystals point
d.bed(C + 1, WATCH + 1, C + 2, "west", "cyan")
d.set(C + 2, WATCH + 1, C + 2, "waxed_copper_grate")
d.set(C + 2, WATCH + 2, C + 2, "potted_azalea_bush")
d.set(C, WATCH + 1, C - 3, slab("trim", top=True))
d.set(C, WATCH + 1, C - 2, stairs("wood", "south"))
d.set(C - 1, WATCH + 1, C - 3, "barrel[facing=up]")
d.set(C - 1, WATCH + 2, C - 3, "potted_blue_orchid")
d.loot(C + 1, WATCH + 1, C - 3, "home", "south")
d.set(C, WATCH + 1, C, "cyan_carpet")
d.set(C + 1, WATCH + 1, C, "cyan_carpet")
# Above it, under the great crystal: what they kept safest
d.loot(C, LOFT + 1, C - 2, "vault", "south")
d.set(C - 2, LOFT + 1, C, "waxed_chiseled_copper")
d.set(C - 2, LOFT + 2, C, "amethyst_cluster[facing=up]")
d.set(C, LOFT + 1, C + 2, "lodestone")
d.set(C, LOFT + 2, C + 2, "amethyst_cluster[facing=up]")

d.life(C + 5, 6, C, "guardian")
d.life(C - 5, 5, C + 1, "guardian")
d.save()
