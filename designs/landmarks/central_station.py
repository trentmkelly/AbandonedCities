"""A through station: a head house on the street, a glass train shed lying across behind it.

  South    the forecourt with a floral clock, bicycles and taxis; the canopy
  Middle   the great hall under its barrel vault; stairs to a gallery, and from there a bridge over the trains
  West     ticket hall, left luggage, washrooms; first-class lounge, control room; lost property, bunks
  East     cafe, flower shop; restaurant and kitchen; the model railway club; a kitchen garden on the roof
  Corner   the clock tower, its stairs winding round the weights
  North    the shed: an express of three coaches, a railcar, a private saloon, and somebody's home under platform 2

Every clock stands at half past ten.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs, turned

d = Design("central_station", "Central station")

LAMP = "redstone_lamp"
WHITE, CREAM, BLACK, GREY = "white_concrete", "white_terracotta", "black_concrete", "light_gray_concrete"
MARBLE, TILE = "smooth_quartz", "dark_prismarine"
IRON = "polished_blackstone"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
GLASS = "glass"
PANE = "glass_pane"

HALL = 31.5                                                         # The middle of the hall, and of the front
TRACKS = {"A": 24, "B": 18, "C": 6}                                  # Where the middle of each track lies
DECK = 2                                                            # Platforms and the floors of coaches


# ------------------------------------------------------------------------------------------------ Tools

def curve(c, middle, half, base, rise):
    """The height of an elliptical vault over the place c."""
    return base + rise * math.sqrt(max(0.0, 1 - ((c - middle) / half) ** 2))


def right(side):
    """The way that is right for someone who looks at a façade on this side."""
    return SIDES[ORDER[(ORDER.index(side) + 3) % 4]]


def wall_pen(side, x, z):
    """Draws on a façade: put(a, y, out, block), a blocks to the viewer's right of x, z and `out` blocks before it."""
    rx, rz = right(side)
    ox, oz = SIDES[side]
    return lambda a, y, out, block: d.set(x + rx * a + ox * out, y, z + rz * a + oz * out, block)


def ends(side):
    """Which way is left and which is right on this façade."""
    r = ORDER[(ORDER.index(side) + 3) % 4]
    return opposite(r), r


class Pen:
    """Draws a train that faces west with its nose at u = 0, anywhere and turned any way. v runs across, h up."""

    def __init__(self, x, y, z, turns=0):
        self.x, self.y, self.z, self.turns = x, y, z, turns % 4

    def set(self, u, h, v, block):
        if callable(block):
            block = block(u, h, v)
        for _ in range(self.turns):
            u, v = -v, u
        if block is not None:
            d.set(self.x + u, self.y + h, self.z + v, turned(block, self.turns))

    def box(self, u1, h1, v1, u2, h2, v2, block):
        for h in range(h1, h2 + 1):
            for v in range(min(v1, v2), max(v1, v2) + 1):
                for u in range(min(u1, u2), max(u1, u2) + 1):
                    self.set(u, h, v, block)

    def both(self, u1, h1, v, u2, h2, block):
        """The same on both sides of the train; stairs and hooks are mirrored."""
        self.box(u1, h1, -v, u2, h2, -v, block)
        name, _, state = block.partition("[")
        state = state.replace("facing=south", "facing=?").replace("facing=north", "facing=south").replace("facing=?", "facing=north")
        self.box(u1, h1, v, u2, h2, v, name + ("[" + state if state else ""))


def clock(side, x, z, y, radius, face=WHITE, mark=BLACK, rim=None, out=0, even=False):
    """A clock that stopped at half past ten. For an even width the middle lies between blocks."""
    put = wall_pen(side, x, z)
    for a in range(-radius - 1, radius + 2):
        for b in range(-radius - 1, radius + 2):
            far = math.hypot(a, b)
            if far <= radius + 0.35:
                put(a, y + b, out, face)
            elif rim and far <= radius + 1.3:
                put(a, y + b, out, rim)
    if radius >= 3:
        for a, b in ((0, radius), (0, -radius), (radius, 0), (-radius, 0)):
            put(a, y + b, out, mark)
    for i in range(0, max(2, radius)):                              # The minute hand points down...
        put(0, y - i, out, mark)
    for i in range(1, max(2, radius - 1)):                          # ...and the hour hand to between ten and eleven
        put(-i, y + i, out, mark)


def lamp_post(x, z, y=1, height=4):
    d.set(x, y, z, "trim")
    d.box(x, y + 1, z, x, y + height - 1, z, "trim_wall")
    d.set(x, y + height, z, LAMP)
    d.set(x, y + height + 1, z, slab("trim"))


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def desk(x1, z1, x2, z2, y, facing="south", material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def chandelier(x, z, y, top, reach=1):
    d.box(x, y + 1, z, x, top, z, "iron_chain[axis=y]")
    d.set(x, y, z, LAMP)
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, y, z + dz, f"iron_trapdoor[facing={side},half=bottom,open=true]")


CASES = ["brown_shulker_box", "red_shulker_box", "barrel[facing=up]", "green_shulker_box", "black_shulker_box", "brown_wool", "cyan_shulker_box", "barrel[facing=east]", "light_gray_shulker_box"]


def case(x, y, z, n=0):
    """A suitcase, a trunk or a bag."""
    d.set(x, y, z, CASES[(x * 5 + z * 7 + y * 3 + n) % len(CASES)])


def trolley(x, z, y, along="x", load=3):
    """A porter's trolley with whatever was on it."""
    dx, dz = (1, 0) if along == "x" else (0, 1)
    for i in range(3):
        d.set(x + dx * i, y, z + dz * i, "wood_slab[type=top]")
        if i < load:
            case(x + dx * i, y + 1, z + dz * i, i)
    d.set(x + dx * 3, y, z + dz * 3, "wood_fence")
    if load > 2:
        case(x + dx, y + 2, z + dz, 4)


# ------------------------------------------------------------------------------------------------ Ground

d.box(0, 0, 0, 63, 0, 63, "paving")
d.box(0, 0, 3, 63, 0, 26, "gravel")
for x in (0, 1, 2, 61, 62, 63):                                     # Where people cross the tracks at both ends
    d.box(x, 0, 3, x, 0, 26, "cobbles")
for middle in TRACKS.values():
    for x in range(0, 64):
        if x % 2 == 0 and 3 <= x <= 60:
            d.box(x, 0, middle - 2, x, 0, middle + 2, "dark_oak_log[axis=z]")
        for z in (middle - 1, middle + 1):
            d.set(x, 0, z, "polished_andesite")

# ------------------------------------------------------------------------------------------------ The train shed

WEST, EAST = 4, 59                                                  # Its two ends
MID = 18                                                            # Its middle line


def vault(z):
    return math.floor(curve(z, MID, 16.7, 9, 15))


RIBS = range(WEST, EAST + 1, 5)
MONITOR = 3                                                         # Half the width of the raised strip along the ridge
for x in range(WEST, EAST + 1):
    rib = x in RIBS
    for z in range(2, 34):
        outward = z - 1 if z <= MID else z + 1
        low = vault(outward) if 2 <= outward <= 34 else 9
        top = vault(z)
        off = abs(z - MID)
        towards = "south" if z < MID else "north"
        if off <= MONITOR and not rib:
            continue
        for y in range(min(low + 1, top), top + 1):
            if rib:
                d.set(x, y, z, stairs("trim", towards) if y == top and low < top else "trim")
            elif off > 12 or off in (4, 8):
                d.set(x, y, z, stairs("roof", towards) if y == top and low < top else "roof")
            else:
                d.set(x, y, z, GLASS)
        if rib and off < 15:                                        # The arch below the roof
            under = vault(outward) if low < top else top - 1
            d.set(x, min(low, top - 1), z, "trim")
for x in range(WEST, EAST + 1):                                     # The raised strip lets out the smoke
    rib = x in RIBS
    for z in (MID - MONITOR, MID + MONITOR):
        d.box(x, 23, z, x, 25, z, "trim" if rib else "iron_bars" if (x - WEST) % 5 in (1, 4) else GLASS)
        d.set(x, 26, z - 1 if z < MID else z + 1, slab("roof"))
    for z in range(MID - MONITOR, MID + MONITOR + 1):
        d.set(x, 26, z, "roof")
        if abs(z - MID) <= 1:
            d.set(x, 27, z, slab("roof"))
for x in RIBS:                                                      # Tie rods, with lamps on them
    d.box(x, 13, 4, x, 13, 32, "iron_chain[axis=z]")
    for z in (12, 24, 30):
        d.set(x, 13, z, "trim_wall")
        d.set(x, 12, z, LAMP)
        d.set(x, 11, z, "iron_trapdoor[facing=north,half=top,open=false]")
    d.box(x, 14, MID, x, 22, MID, "iron_chain[axis=y]")

# The north wall: piers outside, tall windows, pictures inside
d.box(WEST, 1, 2, EAST, 13, 2, "wall")
d.box(WEST, 1, 2, EAST, 1, 2, "foundation")
for x in RIBS:
    d.box(x, 1, 1, x, 10, 1, "accent")
    d.set(x, 1, 1, "foundation")
    d.set(x, 1, 0, stairs("trim", "south"))
    d.set(x, 11, 1, stairs("trim", "south"))
    d.box(x, 1, 3, x, 12, 3, "trim")
    d.set(x, 11, 4, stairs("trim", "north", top=True))
for i, x in enumerate(RIBS):
    if x == EAST:
        break
    d.box(x + 1, 4, 2, x + 4, 8, 2, PANE)
    d.set(x + 1, 8, 2, stairs("trim", "west", top=True))
    d.set(x + 4, 8, 2, stairs("trim", "east", top=True))
    d.box(x + 1, 3, 1, x + 4, 3, 1, slab("trim", top=True))
    d.box(x + 1, 9, 2, x + 4, 9, 2, "trim")
    d.box(x + 1, 11, 1, x + 4, 11, 1, stairs("trim", "south", top=True))
    d.box(x + 1, 12, 1, x + 4, 12, 1, slab("trim"))
    if i % 3 != 1:                                                  # Clipped shrubs along the back street
        d.box(x + 1, 0, 0, x + 4, 0, 1, "grass")
        d.box(x + 1, 1, 1, x + 4, 1, 1, "wood_leaves[persistent=true]")
    else:
        bench(x + 1, 1, x + 4, 1, 1, "north")

# The ends: open below for the trains, a fan of glass above
for x, out in ((WEST, -1), (EAST, 1)):
    for z in range(2, 35):
        top = vault(z)
        off = abs(z - MID)
        for y in range(9, top + 1):
            inner = math.hypot((z - MID) / 16.7, (y - 9) / 15)
            thin = off in (4, 8, 12)
            d.set(x, y, z, "trim" if y in (9, 15) or inner > 0.93 or off == 0 else "trim_wall" if thin else PANE)
            if inner > 0.86:
                d.set(x + out, y, z, "accent")
        for y in range(top + 1, top + 2):
            d.set(x, y, z, slab("trim"))
            d.set(x + out, y, z, slab("trim"))
        d.set(x + out, 9, z, stairs("trim", "east" if out < 0 else "west", top=True))
        d.set(x + out, 10, z, slab("trim")) if d.get(x + out, 10, z) is None else None
    for y in range(24, 28):
        d.box(x, y, MID - 3, x, y, MID + 3, "trim" if y in (24, 27) else GLASS)
        d.box(x + out, y, MID - 3, x + out, y, MID + 3, "accent")
    d.box(x, 28, MID - 2, x + out, 28, MID + 2, slab("trim"))
    d.box(x, 28, MID, x, 29, MID, "trim")
    d.box(x, 30, MID, x, 34, MID, "trim_wall")
    side = "west" if out < 0 else "east"
    clock(side, x + out, MID, 24, 3, rim="trim", out=1)
    for z in (3, 12, 21, 28):
        d.box(x, 1, z, x, 9, z, "trim")
        d.set(x, 1, z, "foundation")
        d.box(x + out, 1, z, x + out, 8, z, "accent")
        d.set(x + out, 1, z, "foundation")
        for side_, dz in (("south", -1), ("north", 1)):
            if d.get(x, 8, z + dz) is None:
                d.set(x, 8, z + dz, stairs("trim", side_, top=True))


# ---- Platforms

def platform(z1, z2, x1=7, x2=56):
    d.box(x1, 1, z1, x2, 1, z2, "accent")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = z in (z1, z2)
            line = z in (z1 + 1, z2 - 1)
            d.set(x, DECK, z, "trim" if edge else "yellow_terracotta" if line else "paving_2" if x % 5 == 4 else "paving")
    for end, step, side in ((x1, -1, "east"), (x2, 1, "west")):
        for i in range(2):
            d.box(end + step * (i + 1), DECK - i, z1, end + step * (i + 1), DECK - i, z2, stairs("trim", side))
            if i == 0:
                d.box(end + step, 1, z1, end + step, 1, z2, "accent")


platform(9, 15)
platform(27, 33)
d.box(7, DECK, 32, 56, DECK, 32, "paving")                          # No yellow line along the building
d.box(7, DECK, 33, 56, DECK, 33, "paving_2")

# ------------------------------------------------------------------------------------------------ Trains

BASALT = "polished_basalt[axis=z]"


def wheel(p, u, v):
    """A driving wheel three blocks across, its middle at u."""
    for du in (-1, 0, 1):
        for h in (1, 2, 3):
            corner = du and h != 2
            block = stairs("red_nether_brick", "east" if du < 0 else "west", top=h == 1) if corner else BASALT if du == 0 and h == 2 else "red_nether_bricks"
            p.set(u + du, h, v, block)


def engine(p):
    """The express engine and its tender, 20 long. Its green is that of old copper and pine woods."""
    body, bstair = "dark_prismarine", "dark_prismarine"
    p.box(0, 2, -2, 0, 2, 2, "red_concrete")                        # Front: beam, buffers, cowcatcher, lamp
    p.box(0, 1, -1, 0, 1, 1, stairs(IRON, "east"))
    for v in (-2, 2):
        p.set(-1, 2, v, "lightning_rod[facing=west]")
    p.box(1, 2, -1, 12, 3, 1, IRON)
    p.box(1, 1, 0, 12, 1, 0, "black_concrete")
    p.box(1, 1, -1, 3, 1, 1, "air")
    for u in (1, 3):
        p.both(u, 1, 1, u, 1, BASALT)
    for u in (5, 8, 11):
        for v in (-1, 1):
            wheel(p, u, v)
    p.both(1, 2, 2, 3, 2, IRON)                                      # Cylinders and rods
    p.both(1, 1, 2, 3, 1, f"{IRON}_slab[type=top]")
    p.both(1, 3, 2, 3, 3, f"{IRON}_slab[type=bottom]")
    p.both(4, 2, 2, 11, 2, "lightning_rod[facing=east]")
    p.both(1, 4, 2, 9, 4, f"{IRON}_slab[type=bottom]")
    for u in range(0, 10):                                          # Smokebox and boiler
        block = IRON if u < 3 else "waxed_cut_copper" if u in (3, 6, 9) else body
        p.box(u, 4, -1, u, 5, 1, block)
        p.set(u, 6, 0, block)
        p.both(u, 6, 1, u, 6, stairs(block, "south"))
    p.set(-1, 5, 0, "waxed_copper_trapdoor[facing=west,half=bottom,open=true]")
    p.set(-1, 4, 0, "polished_blackstone_button[face=wall,facing=west]")
    p.set(0, 7, 0, LAMP)
    p.set(1, 7, 0, "polished_basalt[axis=y]")                        # Chimney with a flared lip
    p.set(1, 8, 0, "hopper[facing=down]")
    p.both(0, 5, 2, 2, 6, "waxed_oxidized_copper_trapdoor[facing=south,half=bottom,open=true]")
    p.set(4, 7, 0, "waxed_copper_block")
    p.set(4, 8, 0, "waxed_cut_copper_slab[type=bottom]")
    p.set(6, 7, 0, body)
    p.set(8, 7, 0, "bell[attachment=floor,facing=west]")
    p.set(9, 7, 0, "lightning_rod[facing=up]")
    p.both(2, 7, 1, 8, 7, None or "air")
    p.box(9, 3, -2, 13, 3, 2, "polished_deepslate")                  # Cab
    p.both(10, 2, 2, 13, 2, IRON)
    p.both(10, 4, 2, 11, 5, body)
    p.both(10, 6, 2, 13, 6, body)
    p.both(11, 5, 2, 11, 6, PANE)
    p.both(13, 4, 2, 13, 5, body)
    p.box(10, 4, -1, 10, 6, 1, body)
    p.both(10, 6, 1, 10, 6, GLASS)
    p.set(10, 4, 0, "blast_furnace[facing=east]")
    p.set(10, 5, 0, "observer[facing=east]")
    for v, what in ((-1, "lever[face=wall,facing=east]"), (0, "lever[face=wall,facing=east]"), (1, "tripwire_hook[facing=east]")):
        p.set(11, 5, v, what)
    p.set(11, 4, 1, stairs("wood", "south"))
    p.box(9, 7, -1, 14, 7, 1, body)
    p.both(9, 7, 2, 14, 7, f"{bstair}_slab[type=bottom]")
    p.box(9, 8, -1, 14, 8, 1, f"{bstair}_slab[type=bottom]")
    p.box(14, 2, -1, 14, 3, 1, "polished_deepslate")                 # Tender
    p.both(14, 2, 2, 14, 2, IRON)
    p.box(15, 2, -2, 20, 2, 2, IRON)
    p.box(15, 3, -2, 20, 5, 2, body)
    p.box(15, 4, -1, 18, 5, 1, lambda u, h, v: "coal_block" if (u * 3 + v) % 4 else "black_concrete")
    p.box(15, 4, 0, 15, 5, 0, "air")
    p.box(16, 6, 0, 18, 6, 0, "coal_block")
    p.set(16, 6, 1, "black_carpet")
    p.set(18, 6, -1, "black_carpet")
    p.both(15, 5, 2, 20, 5, "waxed_cut_copper")
    p.set(20, 6, 0, "iron_trapdoor[facing=west,half=bottom,open=false]")
    for u in (16, 17, 19, 20):
        p.both(u, 1, 1, u, 1, BASALT)


def coach(p, n, low, high, roof="polished_andesite", doors=(1,), side=1, closed=(), floor="wood", gangway=(True, True), line=None):
    """The shell of a coach n long: deck on 2, windows between posts, a rounded roof. `doors` open on `side`; `closed`
    places have no window."""
    p.box(0, 2, -2, n - 1, 2, 2, IRON)
    p.box(1, 2, -1, n - 2, 2, 1, floor)
    for u in (1, 3, n - 4, n - 2):
        p.both(u, 1, 1, u, 1, BASALT)
        p.set(u, 1, 0, IRON)
    p.box(5, 1, -1, n - 6, 1, 1, f"{IRON}_slab[type=top]")
    for u in range(n):
        end = u in (0, n - 1)
        for v in (-2, 2):
            p.set(u, 3, v, low)
            p.set(u, 4, v, high if end or u in closed or u in doors else PANE)
            p.set(u, 5, v, line or high)
        if end:
            p.box(u, 3, -1, u, 3, 1, low)
            p.box(u, 4, -1, u, 5, 1, high)
            if gangway[0 if u == 0 else 1]:
                p.box(u, 3, 0, u, 4, 0, "air")
        p.both(u, 6, 2, u, 6, stairs(roof, "south"))
        p.box(u, 6, -1, u, 6, 1, roof)
        p.box(u, 7, -1, u, 7, 1, roof + "_slab[type=bottom]")
    for u in doors:
        p.box(u, 3, 2 * side, u, 4, 2 * side, "air")


def bellows(p, u):
    p.box(u, 2, -1, u, 2, 1, IRON)
    p.both(u, 3, 1, u, 5, "black_wool")
    p.set(u, 5, 0, "black_wool")
    p.box(u, 6, -1, u, 6, 1, "gray_wool")


def express():
    z = TRACKS["A"]
    engine(Pen(1, 0, z))
    low, high, line = "dark_prismarine", CREAM, "dark_prismarine"

    # The first coach: mail and baggage in front, seats behind
    p = Pen(22, 0, z)
    coach(p, 12, low, high, doors=(2, 10), closed=(3, 4), line=line, gangway=(False, True))
    p.box(2, 3, 2, 3, 4, 2, "air")
    p.box(5, 3, -1, 5, 5, 1, "wood")
    p.box(5, 3, 0, 5, 4, 0, "air")
    p.box(1, 3, -1, 1, 4, -1, "chiseled_bookshelf[facing=south]")
    p.box(2, 3, -1, 3, 3, -1, "barrel[facing=up]")
    p.set(2, 4, -1, "chiseled_bookshelf[facing=south]")
    p.set(1, 3, 1, "red_shulker_box")
    p.set(1, 4, 1, "brown_shulker_box")
    p.set(1, 3, 0, "loot:warehouse[facing=east]")
    p.set(4, 3, -1, "white_wool")
    p.set(4, 4, -1, "white_carpet")
    for u, facing in ((6, "west"), (7, "east"), (9, "west")):
        p.both(u, 3, 1, u, 3, stairs("wood", facing))
    p.set(8, 3, -1, "wood_fence")
    p.set(8, 4, -1, "wood_pressure_plate")
    p.set(10, 3, -1, "cyan_shulker_box")
    p.set(6, 5, 0, LAMP)
    p.set(9, 5, 0, LAMP)

    # The dining car
    bellows(p, 12)
    p = Pen(35, 0, z)
    coach(p, 12, low, high, doors=(10,), closed=(1, 2, 3), line=line, floor="red_wool")
    p.box(1, 2, -1, 3, 2, 1, "white_concrete")                       # Galley
    p.set(1, 3, -1, "smoker[facing=south]")
    p.set(2, 3, -1, "water_cauldron[level=2]")
    p.set(3, 3, -1, "loot:kitchen[facing=south]")
    p.set(1, 5, -1, "wood_trapdoor[facing=south,half=top,open=false]")
    p.set(2, 5, -1, "iron_trapdoor[facing=south,half=top,open=false]")
    p.set(1, 3, 1, "barrel[facing=up]")
    p.set(2, 3, 1, stairs("quartz", "south", top=True))
    p.set(3, 3, 1, stairs("quartz", "south", top=True))
    p.set(3, 4, 1, "cake")
    p.box(4, 3, 1, 4, 5, 1, "dark_oak_planks")
    p.box(4, 3, -1, 4, 5, -1, "dark_oak_planks")
    p.set(4, 5, 0, "dark_oak_planks")
    for v in (-1, 1):
        for u in (5, 8):
            p.set(u, 3, v, stairs("crimson", "west"))
            p.set(u + 1, 3, v, "quartz_slab[type=top]")
            if u + 2 != 10 or v < 0:
                p.set(u + 2, 3, v, stairs("crimson", "east"))
    for u, v, what in ((6, -1, "white_candle[candles=1,lit=false]"), (6, 1, "potted_red_tulip"), (9, -1, "red_candle[candles=2,lit=false]"), (9, 1, "white_candle[candles=1,lit=false]")):
        p.set(u, 4, v, what)
    p.set(6, 5, 0, LAMP)
    p.set(9, 5, 0, LAMP)

    # The sleeping car, with a lounge and a balcony at the tail
    bellows(p, 12)
    p = Pen(48, 0, z)
    coach(p, 13, low, high, doors=(1,), closed=(2, 4, 6), line=line, floor="blue_wool")
    for u in (2, 4, 6):                                              # Compartments on the far side, a passage by the platform
        p.box(u, 3, -1, u, 5, 0, "dark_oak_planks")
    for u, colour in ((3, "white"), (5, "light_blue")):
        p.set(u, 3, 0, f"{colour}_bed[facing=north,part=foot]")
        p.set(u, 3, -1, f"{colour}_bed[facing=north,part=head]")
        p.set(u, 5, -1, "wood_slab[type=top]")
    p.set(1, 3, -1, "brown_shulker_box")
    p.set(1, 3, 0, "water_cauldron[level=1]")
    p.box(7, 2, -1, 9, 2, 1, "red_wool")
    p.set(7, 3, -1, stairs("dark_oak", "west"))
    p.set(8, 3, -1, stairs("dark_oak", "north"))
    p.set(9, 3, -1, "jukebox")
    p.set(9, 3, 1, stairs("dark_oak", "south"))
    p.set(8, 5, 0, LAMP)
    p.set(4, 5, 1, LAMP)
    p.box(10, 3, -2, 10, 5, 2, high)
    p.box(10, 3, -2, 10, 3, 2, low)
    p.box(10, 3, 0, 10, 4, 0, "air")
    p.both(10, 4, 1, 10, 4, GLASS)
    for u in (11, 12):
        p.box(u, 3, -2, u, 5, 2, "air")
        p.both(u, 3, 2, u, 3, "iron_bars")
    p.box(12, 3, -2, 12, 3, 2, "iron_bars")
    p.both(12, 4, 2, 12, 5, POST)
    p.box(11, 3, -1, 11, 3, -1, stairs("dark_oak", "north"))


def railcar():
    """Two short cars, red and cream, with rounded noses at both ends."""
    p = Pen(35, 0, TRACKS["B"])
    red, cream, roof = "mangrove", "smooth_quartz", "polished_andesite"
    n = 21
    coach(p, n, "mangrove_planks", cream, roof, doors=(3, 9, 12, 18), side=-1, closed=(10,), gangway=(False, False), floor="light_gray_wool", line="mangrove_planks")
    for u, facing, tip in ((0, "east", -1), (n - 1, "west", n)):
        p.box(tip, 2, -2, tip, 2, 2, stairs(red, facing))
        p.box(tip, 1, -1, tip, 1, 1, stairs(IRON, facing, top=True))
        p.box(u, 3, -2, u, 3, 2, "mangrove_planks")
        p.box(u, 4, -2, u, 5, 2, "gray_stained_glass")
        p.box(tip, 3, -1, tip, 3, 1, stairs(red, facing))
        p.both(u, 4, 2, u, 5, cream)
        p.box(u, 6, -1, u, 6, 1, stairs(roof, facing))
        p.both(u, 6, 2, u, 6, f"{roof}_slab[type=bottom]")
        p.box(u, 7, -1, u, 7, 1, "air")
        p.set(tip, 2, -1, LAMP)
        p.set(tip, 2, 1, LAMP)
    p.box(10, 3, -2, 10, 6, 2, "black_wool")                         # Where the two cars join
    p.box(10, 7, -1, 10, 7, 1, "air")
    p.box(10, 3, 0, 10, 4, 0, "air")
    for u in (10,):
        p.set(u, 1, 0, IRON)
        p.both(u, 1, 1, u, 1, BASALT)
    for u in (1, 19):                                                # Driving seats
        p.set(u, 3, 0, stairs("polished_andesite", "east" if u == 1 else "west", top=True))
        p.set(u, 4, 0, "lever[face=floor,facing=west]")
        p.set(u, 3, 1, "iron_block")
    p.set(2, 3, 0, stairs("polished_andesite", "east"))
    p.set(18, 3, 0, stairs("polished_andesite", "west"))
    for u, facing in ((4, "west"), (6, "east"), (7, "west"), (13, "west"), (15, "east"), (16, "west")):
        for v in (-1, 1):
            p.set(u, 3, v, stairs("warped", facing))
    p.set(8, 3, 1, "green_shulker_box")
    p.set(14, 3, 1, "brown_shulker_box")
    for u in (5, 8, 14, 17):
        p.set(u, 5, 0, LAMP)
    p.both(4, 7, 2, 4, 7, "air")
    p.box(13, 7, 0, 16, 7, 0, "polished_andesite")                   # Radiators on the roof
    p.box(4, 7, 0, 6, 7, 0, "iron_trapdoor[facing=west,half=bottom,open=false]")


def saloon():
    """Somebody important's own carriage, left on the far track."""
    p = Pen(12, 0, TRACKS["C"])
    blue, gold = "blue_concrete", "gold_block"
    coach(p, 15, blue, blue, "smooth_quartz", doors=(2,), side=1, closed=(5, 9), gangway=(False, False), floor="dark_oak_planks", line=blue)
    for u in range(15):
        p.both(u, 2, 2, u, 2, "yellow_terracotta")
    p.both(0, 5, 2, 0, 5, gold)
    p.both(14, 5, 2, 14, 5, gold)
    p.box(3, 3, 0, 3, 5, 0, "dark_oak_planks")
    p.box(3, 3, -1, 3, 5, -1, "dark_oak_planks")
    p.set(3, 5, 1, "dark_oak_planks")
    p.set(1, 3, -1, "potted_fern")
    p.set(1, 3, 0, stairs("dark_oak", "west"))
    p.box(4, 2, -1, 8, 2, 1, "red_wool")                             # The table where it was all decided
    p.box(5, 3, 0, 7, 3, 0, "dark_oak_slab[type=top]")
    p.set(5, 4, 0, "white_candle[candles=3,lit=false]")
    p.set(7, 4, 0, "light_blue_carpet")
    p.set(6, 4, 0, "white_carpet")
    for u in (5, 7):
        p.set(u, 3, -1, stairs("dark_oak", "north"))
    p.set(8, 3, -1, "polished_blackstone_stairs[facing=east,half=bottom]")
    p.set(8, 3, 0, "gold_block")
    p.box(9, 3, -1, 9, 5, 0, "dark_oak_planks")
    p.set(9, 5, 1, "dark_oak_planks")
    p.box(10, 2, -1, 13, 2, 1, "purple_wool")
    p.set(12, 3, -1, "purple_bed[facing=east,part=foot]")
    p.set(13, 3, -1, "purple_bed[facing=east,part=head]")
    p.set(13, 3, 0, "wood_slab[type=top]")
    p.set(13, 4, 0, "gold_block")
    p.set(13, 3, 1, "loot:treasure[facing=west]")
    p.set(10, 3, -1, "bookshelf")
    p.set(10, 4, -1, "bookshelf")
    for u in (6, 11):
        p.set(u, 5, 0, LAMP)
    p.box(15, 1, -1, 15, 7, -1, "ladder[facing=east]")


express()
railcar()
saloon()

# Buffer stops keep the empty end of the middle track
d.box(8, 1, 17, 8, 2, 19, "red_concrete")
for z in (16, 20):
    d.box(8, 1, z, 8, 3, z, log("wood_beam"))
d.box(8, 3, 17, 8, 3, 19, slab("wood"))
for z in (17, 19):
    d.set(9, 2, z, "lightning_rod[facing=east]")
    d.set(7, 1, z, stairs("wood", "east"))
# A platelayers' trolley, pump handle and all
d.box(22, 1, 17, 25, 1, 19, slab("wood", top=True))
d.set(23, 2, 18, "wood_fence")
d.set(24, 2, 18, "wood_fence")
d.box(22, 3, 18, 25, 3, 18, "lightning_rod[facing=east]")
d.set(22, 2, 17, "barrel[facing=up]")
d.set(25, 2, 19, "wood_fence")

# ------------------------------------------------------------------------------------------------ The head house: masses

F1, F2, TOP = 8, 13, 18                                              # First and second floor, and the roofs

d.box(2, 0, 34, 61, 0, 52, "foundation")
for x1, x2 in ((2, 17), (46, 61)):
    d.walls(x1, 1, 34, x2, TOP, 52, "wall")
    for level in (0, F1, F2):
        d.box(x1 + 1, level, 35, x2 - 1, level, 51, "floor")
    d.box(x1 + 1, TOP, 35, x2 - 1, TOP, 51, "flat_roof")
d.box(17, 1, 34, 46, TOP, 34, "wall")

# ---- The hall and its barrel vault


def barrel(x):
    return math.floor(curve(x, HALL, 15.6, 16, 13))


STARS = {(22, 38), (24, 41), (25, 45), (28, 44), (29, 40), (27, 37), (21, 48), (34, 37), (36, 41), (39, 43), (41, 40), (38, 47), (35, 49), (31, 47), (32, 42), (42, 46), (26, 49), (30, 50), (40, 36)}
for z in range(34, 53):
    rib = z in (34, 35, 39, 43, 47, 51, 52)
    for x in range(17, 47):
        outward = x - 1 if x < HALL else x + 1
        low = barrel(outward) if 17 <= outward <= 46 else TOP
        top = barrel(x)
        for y in range(min(low + 1, top), top + 1):
            d.set(x, y, z, stairs("roof", "east" if x < HALL else "west") if y == top and low < top else "roof")
        if 35 <= z <= 51 and 18 <= x <= 45:                         # The painted sky, between white ribs
            for y in range(min(low, top - 1), top):
                d.set(x, y, z, MARBLE if rib else "gold_block" if (x, z) in STARS else "blue_terracotta" if x % 7 else "cyan_terracotta")
            if rib and 35 < z < 51:
                d.set(x, min(low, top - 1) - 1, z, "quartz_slab[type=top]" if low >= top else stairs("quartz", "west" if x < HALL else "east", top=True))
for x in range(28, 36):                                              # A strip of daylight along the crown
    for z in range(36, 51):
        if z not in (39, 43, 47):
            for y in range(26, 31):
                if d.get(x, y, z) is not None:
                    d.set(x, y, z, GLASS if 29 <= x <= 34 and y >= 28 else None)
            if 29 <= x <= 34:
                d.clear(x, 26, z, x, 27, z)
                d.set(x, 28, z, GLASS)
                d.clear(x, 29, z, x, 29, z)
for z in (34, 52):                                                   # Gable walls under the vault
    for x in range(17, 47):
        d.box(x, TOP + 1 if x in (17, 46) else 1, z, x, barrel(x) - 1, z, "wall")
for x in (17, 46):
    d.box(x, 1, 35, x, TOP - 2, 51, MARBLE)
    d.box(x, TOP, 35, x, barrel(x) - 1, 51, "wall")
d.box(18, 0, 35, 45, 0, 51, WHITE)
d.clear(18, 1, 35, 45, 15, 51)

# The gallery along the north side
d.box(18, F1, 35, 45, F1, 39, "polished_diorite")
d.box(18, F1 - 1, 39, 45, F1 - 1, 39, MARBLE)
d.box(18, F1, 40, 45, F1, 40, "quartz_slab[type=top]")
d.box(21, F1 + 1, 40, 42, F1 + 1, 40, "trim_wall")

# ---- Façade pieces


def bay(side, plane, first, floors=(0, F1, F2), ground="arch", width=4):
    """One bay of a wing: an arch below, a wide window above it, two small ones on top. `first` is its lowest coordinate."""
    dx, dz = SIDES[side]
    low, high = ("north", "south") if dx else ("west", "east")

    def put(a, y, out, block):
        if dx:
            d.set(plane + dx * out, y, first + a, block)
        else:
            d.set(first + a, y, plane + dz * out, block)
    last = width - 1
    for a in range(width):
        if 0 in floors:
            for y in range(1, 8):
                if ground == "arch":
                    glass = 2 <= y <= 6
                    put(a, y, 0, PANE if glass else "accent")
                elif ground == "door":
                    put(a, y, 0, None if y < 4 else PANE if y < 7 else "accent")
            put(a, 7, 1, "trim")
            if ground == "arch":
                put(a, 1, 1, slab("trim", top=True))
            put(a, 6, 1, stairs("trim", low, top=True) if a == 0 else stairs("trim", high, top=True) if a == last else slab("trim", top=True))
        put(a, F1, 1, slab("trim"))
        if F1 in floors:
            for y in range(F1 + 2, F1 + 5):
                put(a, y, 0, PANE)
            put(a, F1 + 1, 1, stairs("trim", opposite(side), top=True))
            put(a, F1 + 5, 0, "trim")
            put(a, F1 + 4, 1, slab("trim", top=True))
        if F2 in floors and 0 < a < last:
            put(a, F2 + 2, 0, PANE)
            put(a, F2 + 3, 0, PANE)
            put(a, F2 + 1, 1, slab("trim", top=True))
            put(a, F2 + 4, 0, "trim")
        put(a, TOP, 1, stairs("trim", opposite(side), top=True))
        put(a, TOP - 1, 1, stairs("trim", opposite(side), top=True)) if a in (0, last) else None


def pier(side, plane, at, top=TOP):
    dx, dz = SIDES[side]
    for y in range(1, top + 1):
        block = "foundation" if y == 1 else "trim" if y in (7, 8, top) else "accent"
        d.set(plane + dx if dx else at, y, at if dx else plane + dz, block)


for x in (2, 7, 12):
    pier("south", 52, x)
for x in (3, 8, 13):
    bay("south", 52, x)
bay("south", 52, 47, ground="arch")
for z in (34, 39, 44, 49):
    pier("west", 2, z)
for z, ground in ((35, "arch"), (40, "arch"), (45, "arch")):
    bay("west", 2, z, ground=ground)
d.box(2, 2, 50, 2, 6, 51, PANE)
d.box(1, 1, 50, 1, 1, 51, slab("trim", top=True))
d.box(1, 7, 50, 1, 8, 51, "trim")
d.box(2, 10, 50, 2, 12, 51, PANE)
d.box(1, TOP, 50, 1, TOP, 51, stairs("trim", "east", top=True))
d.box(2, 1, 40, 2, 3, 41, "air")                                     # The side door to the passage
d.box(1, 1, 40, 1, 1, 43, "air")
d.door(2, 1, 40, "east", hinge="left", open=True)
d.door(2, 1, 41, "east", hinge="right", open=True)
for z in (34, 39):
    pier("east", 61, z)
for z in (35, 40):
    bay("east", 61, z, width=4 if z == 35 else 3)

# Windows from the upper rooms and the ground floor into the shed
for x in range(4, 59):
    if 18 <= x <= 45:
        continue
    if x % 5 in (0, 1, 2):
        d.box(x, 10, 34, x, 12, 34, PANE)
        d.box(x, 4, 34, x, 6, 34, PANE)
    d.set(x, 9, 33, slab("trim", top=True))
    d.set(x, 7, 33, slab("trim"))

# West wing: a mansard with dormers and an iron crest
d.hip_roof(1, 33, 17, 53, TOP + 1, height=4)
d.box(5, TOP + 4, 37, 13, TOP + 4, 49, "roof")
d.box(5, TOP + 5, 37, 13, TOP + 5, 49, "flat_roof")
for x in range(5, 14):
    for z in (37, 49):
        d.set(x, TOP + 6, z, "iron_bars")
for z in range(37, 50):
    for x in (5, 13):
        d.set(x, TOP + 6, z, "iron_bars")
for x, z in ((5, 37), (13, 37), (5, 49), (13, 49)):
    d.set(x, TOP + 6, z, "trim")
    d.set(x, TOP + 7, z, "trim_wall")


def dormer(side, plane, middle, y):
    """A round-headed dormer that stands in the mansard; `plane` is the outer edge of the roof."""
    dx, dz = SIDES[side]
    low, high = ("north", "south") if dx else ("west", "east")

    def put(a, h, depth, block):
        d.set(plane - dx * depth if dx else middle + a, y + h, middle + a if dx else plane - dz * depth, block)
    for depth in (1, 2, 3, 4):
        for h in range(0, 4):
            put(-1, h, depth, "accent")
            put(2, h, depth, "accent")
            put(0, h, depth, PANE if depth == 1 and h in (1, 2) else "accent")
            put(1, h, depth, PANE if depth == 1 and h in (1, 2) else "accent")
        put(-1, 4, depth, stairs("roof", high))
        put(2, 4, depth, stairs("roof", low))
        put(0, 4, depth, "roof")
        put(1, 4, depth, "roof")
    put(0, 5, 1, slab("trim"))
    put(1, 5, 1, slab("trim"))
    put(-1, 3, 1, "trim")
    put(2, 3, 1, "trim")


for x in (4, 9):
    dormer("south", 53, x, TOP + 1)
for z in (37, 42, 47):
    dormer("west", 1, z, TOP + 1)
d.box(14, TOP, 36, 15, TOP + 10, 37, "wall")                          # Chimneys
d.box(14, TOP + 9, 36, 15, TOP + 9, 37, "trim")
for z in (36, 37):
    d.set(14, TOP + 11, z, "trim_wall")
    d.set(15, TOP + 11, z, "trim_wall")

# ---- The front of the hall: two pylons, and a window as wide as a street between them

for x1, x2 in ((17, 20), (43, 46)):
    d.box(x1, 1, 51, x2, 24, 54, "wall")
    d.box(x1, 1, 51, x2, 2, 54, "foundation")
    for x in (x1, x2):
        d.box(x, 3, 54, x, 23, 54, "accent")
        d.box(x, 3, 51, x, 23, 51, "accent") if x not in (18, 45) else None
    for y in (8, 18):
        d.box(x1, y, 54, x2, y, 54, "trim")
        d.box(x1, y, 55, x2, y, 55, stairs("trim", "north", top=True))
        d.box(x1, y + 1, 55, x2, y + 1, 55, slab("trim"))
    d.box(x1 + 1, 10, 54, x2 - 1, 16, 54, "trim")                     # A tall niche with a lamp bracket
    d.box(x1 + 1, 11, 54, x2 - 1, 15, 54, "air")
    d.box(x1 + 1, 11, 53, x2 - 1, 15, 53, "accent")
    d.box(x1 + 1, 11, 54, x2 - 1, 11, 54, stairs("trim", "north"))
    d.box(x1 + 1, 12, 54, x2 - 1, 13, 54, LAMP)
    d.box(x1 + 1, 14, 54, x2 - 1, 14, 54, slab("trim"))
    d.walls(x1 - 0, 24, 51, x2 + 0, 24, 54, "trim")
    for z in (50, 55):
        d.box(x1, 24, z, x2, 24, z, stairs("trim", "south" if z == 50 else "north", top=True))
    d.box(x1 + 0, 25, 51, x2, 25, 54, "accent")
    d.hip_roof(x1, 51, x2, 54, 26, material="trim")
    d.box(x1 + 1, 28, 52, x2 - 1, 29, 53, LAMP)
    d.box(x1 + 1, 30, 52, x2 - 1, 30, 53, slab("trim"))
    d.box(x1 + 1, 27, 52, x2 - 1, 27, 53, "trim")
d.clear(18, 1, 51, 20, 15, 51)
d.clear(43, 1, 51, 45, 15, 51)

SPRING, RADIUS = 12, 10.6
for x in range(21, 43):
    for y in range(6, 24):
        a = x - HALL
        far = math.hypot(a, max(0, y - SPRING))
        if far <= RADIUS:
            thick = y in (7, SPRING) or abs(a) in (3.5, 7.5) and y < 7
            d.set(x, y, 52, "trim" if thick else "trim_wall" if abs(a) in (3.5, 7.5) else PANE)
        elif far <= RADIUS + 1.2:
            d.set(x, y, 52, "trim")
            d.set(x, y, 53, "trim")
        elif far <= RADIUS + 2.4 and y > SPRING:
            d.set(x, y, 53, "accent")
for x in range(17, 47):                                              # The gable follows the vault, one step higher
    top = barrel(x) + 1
    outward = barrel(x - 1 if x < HALL else x + 1) + 1 if 17 < x < 46 else 18
    for y in range(min(outward, top), top + 1):
        d.set(x, y, 52, "wall")
        d.set(x, y, 53, "trim")
    d.set(x, top + 1, 52, slab("trim"))
    d.set(x, top + 1, 53, slab("trim"))
    d.set(x, top - 1, 53, "wall") if d.get(x, top - 1, 53) is None else None
    for y in range(24, top - 1):
        d.set(x, y, 53, "wall") if d.get(x, y, 53) is None and 21 <= x <= 42 else None

# The winged wheel on top
WHEEL = 33.5
for x in range(27, 37):
    for y in range(28, 39):
        a, b = x - HALL, y - WHEEL
        far = math.hypot(a, b)
        if 3.2 < far <= 4.6:
            d.set(x, y, 53, "trim")
            d.set(x, y, 54, "trim")
        elif far <= 3.2 and abs(a) == abs(b):
            d.set(x, y, 53, "trim")
            if far < 1:
                d.set(x, y, 54, "trim")
for i, (low, high) in enumerate(((31, 34), (32, 34), (32, 35), (33, 35), (33, 35), (34, 36), (34, 36), (35, 36), (35, 37), (36, 37))):
    for x, inward in ((26 - i, "east"), (37 + i, "west")):
        d.box(x, low, 53, x, high, 53, "trim")
        d.set(x, high + 1, 53, stairs("trim", opposite(inward)) if i in (1, 4, 7) else slab("trim") if i < 9 else None)
        d.set(x, low - 1, 53, stairs("trim", opposite(inward), top=True) if i not in (2, 4) else None)
d.box(27, 28, 53, 36, 29, 53, "trim")
d.box(28, 27, 54, 35, 27, 54, stairs("trim", "north", top=True))

# Doors under the window
d.box(21, 1, 52, 42, 5, 52, "accent")
d.box(21, 6, 52, 42, 6, 52, "trim")
for x in (22, 26, 30, 35, 39):
    wide = 4 if x == 30 else 3 if x in (22, 39) else 3
for first, wide in ((22, 3), (26, 3), (30, 4), (35, 3), (39, 3)):
    d.box(first, 1, 52, first + wide - 1, 3, 52, "air")
    d.box(first, 4, 52, first + wide - 1, 5, 52, PANE)
    d.box(first, 3, 52, first + wide - 1, 3, 52, slab("trim", top=True))
for x, hinge, way in ((30, "left", True), (33, "right", True), (22, "left", False), (24, "right", True), (26, "left", True), (28, "right", False), (35, "left", True), (37, "right", True), (39, "left", False), (41, "right", False)):
    d.door(x, 1, 52, "north", hinge=hinge, open=way)

# ---- The canopy

for x in range(21, 43):
    for z in range(53, 58):
        edge = z == 57 or x in (21, 42)
        beam = x in (25, 29, 34, 38)
        d.set(x, 7, z, "trim" if edge or beam else GLASS)
    d.set(x, 8, 57, "trim_wall" if x % 2 else "trim")
    d.set(x, 6, 57, stairs("trim", "north", top=True) if x not in (21, 42) else "trim")
for x in (21, 25, 29, 34, 38, 42):
    d.box(x, 1, 57, x, 6, 57, "trim_wall")
    d.set(x, 1, 57, "trim")
    d.set(x, 6, 57, "trim")
    d.set(x, 8, 57, "trim")
    d.set(x, 9, 57, slab("trim"))
    d.set(x, 6, 56, stairs("trim", "south", top=True))
for x in (23, 27, 36, 40):
    d.set(x, 6, 55, LAMP)

# ------------------------------------------------------------------------------------------------ The clock tower

TX1, TZ1, TX2, TZ2 = 51, 43, 61, 53
ROOM, BELL = 38, 50                                                   # The floor of the clock room and of the belfry
d.box(TX1, 0, TZ1, TX2, 0, TZ2, "foundation")
d.walls(TX1, 1, TZ1, TX2, BELL, TZ2, "wall")
d.clear(TX1 + 1, 1, TZ1 + 1, TX2 - 1, BELL, TZ2 - 1)
d.box(TX1 + 1, 0, TZ1 + 1, TX2 - 1, 0, TZ2 - 1, "paving_2")
for x in (TX1, TX2):
    for z in (TZ1, TZ2):
        d.box(x, 1, z, x, BELL, z, "accent")
        d.box(x, 1, z, x, 2, z, "foundation")

# Flights of two along the walls, round an open well: south-east, north-east, north-west, south-west
CORNERS = {"SE": (59, 51), "NE": (59, 44), "NW": (52, 44), "SW": (52, 51)}


def landing(corner, y):
    x, z = CORNERS[corner]
    d.box(x, y, z, x + 1, y, z + 1, "wood")


def climb(start, y, rise, reach=5):
    """From the landing on layer y in this corner along the next wall. Flat stretches make up what is missing."""
    lanes = {"SE": ("north", 59, 50), "NE": ("west", 58, 44), "NW": ("south", 52, 46), "SW": ("east", 54, 51)}
    facing, x, z = lanes[start]
    dx, dz = SIDES[facing]
    wx, wz = (1, 0) if dz else (0, 1)
    flat = reach - rise
    for i in range(reach):
        for w in range(2):
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            if i < flat:
                d.set(px, y, pz, "wood")
            else:
                h = y + 1 + i - flat
                d.set(px, h, pz, stairs("wood", facing))
                d.set(px, h - 1, pz, stairs("wood", opposite(facing), top=True))

route = [("SE", 0, 4), ("NE", 4, 4), ("NW", 8, 5), ("SW", 13, 5), ("SE", 18, 0), ("NE", 18, 5), ("NW", 23, 5), ("SW", 28, 5), ("SE", 33, 5)]
for corner, y, rise in route:
    climb(corner, y, rise)
    if y:
        landing(corner, y)
for y, corner in ((8, "NW"), (13, "SW"), (18, "SE"), (18, "NE"), (23, "NW"), (28, "SW"), (33, "SE")):
    landing(corner, y)

# The clock room fills the whole width; the stair comes up through its floor in the north-east
for x in range(TX1 + 1, TX2):
    for z in range(TZ1 + 1, TZ2):
        if not (x >= 59 and 46 <= z <= 50):
            d.set(x, ROOM, z, "wood")
d.box(58, ROOM + 1, 46, 58, ROOM + 1, 50, "wood_fence")
d.box(59, ROOM + 1, 51, 60, ROOM + 1, 51, "wood_fence")
d.box(TX1 + 1, BELL, TZ1 + 1, TX2 - 1, BELL, TZ2 - 1, "floor")

# Outside: piers, slots, a girdle, the four dials
for side, cx, cz in (("south", 56, TZ2), ("north", 56, TZ1), ("east", TX2, 48), ("west", TX1, 48)):
    put = wall_pen(side, cx, cz)
    base = 1 if side in ("south", "east") else 19 if side == "north" else 25
    left, r = ends(side)
    for a in (-5, 5):
        for y in range(base, ROOM - 1):
            put(a, y, 1, "foundation" if y < 3 else "trim" if y in (8, 18, 28) else "accent")
    for a in (-2, 2):
        for y in range(max(base, 10), ROOM - 3):
            put(a, y, 1, "accent") if y > base else None
        put(a, ROOM - 3, 1, stairs("trim", opposite(side)))
    for y in range(max(base + 1, 10), ROOM - 4):                       # A strip of windows between them
        for a in (-1, 0, 1):
            band = y % 5 == 3
            put(a, y, 0, "trim" if band else PANE if y % 5 != 4 else "accent")
            if band:
                put(a, y, 1, slab("trim"))
    for a in range(-4, 5):
        if side in ("south", "east"):
            put(a, 8, 1, "trim")
            put(a, 18, 1, slab("trim"))
    # The clock stage stands out by a block
    for a in range(-6, 7):
        put(a, ROOM - 1, 1, stairs("trim", opposite(side), top=True))
        put(a, ROOM, 1, "trim")
        for y in range(ROOM + 1, BELL - 1):
            if abs(a) >= 5:
                put(a, y, 1, "accent")
        put(a, BELL - 1, 1, "trim")
        put(a, BELL - 1, 2, stairs("trim", opposite(side), top=True))
        put(a, BELL, 1, "trim")
        put(a, BELL, 2, slab("trim"))
    clock(side, cx, cz, 43, 4, rim="trim")
    for a in range(-2, 3):                                           # Glass in the middle of the dial lights the works
        for b in range(-2, 3):
            if a > 0 or a == -1 and b < 0 or a == -2 and b < 2 or b == 2 and a in (-1, 0) or (a, b) == (0, 1):
                put(a, 43 + b, 0, "white_stained_glass")
    for a in range(-4, 5):
        put(a, ROOM + 1, 1, slab("trim")) if abs(a) > 1 else None
        for y in (47, 48):
            if abs(a) >= 3 and y == 48 or abs(a) >= 4:
                put(a, y, 1, "trim")
        for y in (39, 40):
            if abs(a) >= 4:
                put(a, y, 1, "trim")
for x in (50, 62):
    for z in (42, 54):
        for y in range(ROOM - 1, BELL + 1):
            d.set(x, y, z, "accent" if ROOM < y < BELL - 1 else "trim")
        d.set(x, BELL + 1, z, "trim")
        d.box(x, BELL + 2, z, x, BELL + 4, z, "trim_wall")
        d.set(x, BELL + 5, z, slab("trim"))

# The belfry: three arches a side
for x in range(TX1, TX2 + 1):
    for z in range(TZ1, TZ2 + 1):
        onx, onz = x in (TX1, TX2), z in (TZ1, TZ2)
        if not (onx or onz):
            continue
        a = x - TX1 if onz else z - TZ1
        post = a in (0, 1, 5, 9, 10)
        d.box(x, BELL + 1, z, x, BELL + 6, z, "accent" if post else "air")
        d.box(x, BELL + 7, z, x, BELL + 8, z, "trim" if not (onx and onz) else "accent")
        if not post:
            d.set(x, BELL + 1, z, "trim_wall")
            if a in (2, 4, 6, 8):
                low, high = ("west", "east") if onz else ("north", "south")
                d.set(x, BELL + 6, z, stairs("trim", low if a in (2, 6) else high, top=True))
            else:
                d.set(x, BELL + 6, z, "air")
d.box(TX1 + 1, BELL + 8, TZ1 + 1, TX2 - 1, BELL + 8, TZ2 - 1, "wood")
for x in range(TX1 - 1, TX2 + 2):
    for z in range(TZ1 - 1, TZ2 + 2):
        side = "south" if z == TZ1 - 1 else "north" if z == TZ2 + 1 else "east" if x == TX1 - 1 else "west" if x == TX2 + 1 else None
        if side:
            d.set(x, BELL + 8, z, stairs("trim", side, top=True))
            d.set(x, BELL + 9, z, slab("roof"))
# A steep roof in two slopes with a lantern
y = BELL + 9
for i in range(0, 6):
    x1, z1, x2, z2 = TX1 + i, TZ1 + i, TX2 - i, TZ2 - i
    steps = (1 if i < 2 else 3 if i < 5 else 4)
    if x1 > x2:
        break
    for s in range(steps):
        last = s == steps - 1
        if i == 5:
            break
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                side = "south" if z == z1 else "north" if z == z2 else "east" if x == x1 else "west" if x == x2 else None
                if side:
                    d.set(x, y, z, stairs("roof", side) if last else "roof")
        y += 1
SPIRE = y
d.box(55, y - 1, 47, 57, y - 1, 49, "trim")
d.walls(55, y, 47, 57, y + 2, 49, lambda x, y, z: "trim_wall" if (x != 56 and z != 48) else None)
d.set(56, y, 48, LAMP)
d.box(55, y + 3, 47, 57, y + 3, 49, "roof")
d.hip_roof(54, 46, 58, 50, y + 3, material="roof")
d.box(56, y + 6, 48, 56, y + 7, 48, "trim_wall")
d.box(56, y + 8, 48, 56, y + 10, 48, "lightning_rod[facing=up]")

# ================================================================================================ Inside

def lining(x1, z1, x2, z2, floor, height, upper, lower=None):
    """Plaster and a dado on the inside of a room's walls, wherever there is no window or door behind."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            behind = [(x + dx, z + dz) for dx, dz in SIDES.values() if not (x1 <= x + dx <= x2 and z1 <= z + dz <= z2)]
            for y in range(floor + 1, floor + height + 1):
                for bx, bz in behind:
                    block = d.get(bx, y, bz)
                    if block and split(block)[0] in ("wall", "accent", "trim", "foundation"):
                        d.set(x, y, z, lower if lower and y == floor + 1 else upper)


def tiles(x1, z1, x2, z2, y, one, two):
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: one if (x + z) % 2 else two)


def doors(x, z, floor, facing, wide=1, open=False, material="wood"):
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    d.clear(x, floor + 1, z, x + dx * (wide - 1), floor + 2, z + dz * (wide - 1))
    for i in range(wide):
        left = (i == 0) == (facing in ("north", "east"))
        d.door(x + dx * i, floor + 1, z + dz * i, facing, material, "left" if left or wide == 1 else "right", open)


def small_clock(side, x, y, z):
    """Three blocks square, on the wall of a pillar or a cube."""
    put = wall_pen(side, x, z)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            put(a, y + b, 0, BLACK if (a, b) in ((0, 0), (0, -1), (-1, 1)) else WHITE)


# ------------------------------------------------------------------------------------------------ The great hall

d.box(18, 1, 34, 45, 15, 34, MARBLE)
d.box(18, 1, 34, 45, 3, 34, TILE)
for x in range(18, 46):                                             # The floor: a star of black and green in white marble
    for z in range(35, 52):
        a, b = x - 32, z - 45
        far = math.hypot(a, b)
        ray = min(abs(a), abs(b)) <= (7.5 - max(abs(a), abs(b))) / 3
        block = BLACK if ray and far < 7.5 else TILE if 5.4 < far <= 6.5 or x in (22, 41) else "polished_diorite" if far <= 5.4 or x < 22 or x > 41 else MARBLE
        d.set(x, 0, z, block)
for x in (18, 45):                                                   # A dado of green tiles; pilasters under the ribs
    out = 17 if x == 18 else 46
    d.box(out, 1, 35, out, 3, 51, TILE)
    d.box(out, 4, 35, out, 4, 51, "waxed_cut_copper")
    for z in (39, 43, 47, 51):
        d.box(x, 9 if z < 48 else 1, z, x, 15, z, MARBLE)
        d.set(x, 14, z, "gold_block")
    for z in (41, 45, 49):                                          # Lamps like opened fans
        d.set(x, 12, z, LAMP)
        d.set(x, 11, z, stairs("quartz", "west" if x == 18 else "east", top=True))

# Three arches to the platforms, with steps up
for x1, x2 in ((21, 26), (28, 35), (37, 42)):
    d.clear(x1, 1, 34, x2, 6, 34)
    d.box(x1, 1, 34, x2, 1, 34, "accent")
    d.box(x1, DECK, 34, x2, DECK, 34, "trim")
    d.box(x1, DECK, 35, x2, DECK, 35, stairs("trim", "north"))
    d.box(x1, 1, 35, x2, 1, 35, "accent")
    d.box(x1, 1, 36, x2, 1, 36, stairs("trim", "north"))
    for y in (6,):
        d.set(x1, y, 34, stairs("quartz", "west", top=True))
        d.set(x2, y, 34, stairs("quartz", "east", top=True))
for x in (27, 36):
    d.box(x, 1, 35, x, 2, 36, TILE)
    d.set(x, 3, 35, "potted_fern")
for x in (20, 43):
    d.box(x, 1, 35, x, 1, 36, MARBLE)
    d.set(x, 2, 35, "potted_azalea_bush")
for x in (21, 27, 36, 42):                                           # Columns under the gallery
    d.box(x, 1, 39, x, 6, 39, MARBLE)
    d.set(x, 1, 39, TILE)
    d.set(x, 6, 39, "gold_block")
    for side, dx in (("west", 1), ("east", -1)):
        if d.get(x + dx, 6, 39) is None:
            d.set(x + dx, 6, 39, stairs("quartz", side, top=True))
for x in (24, 31, 32, 39):
    d.set(x, F1 - 1, 37, LAMP)

# Stairs to the gallery, with a passage under each
for x1, rail, inner in ((18, 21, 20), (43, 42, 43)):
    d.flight(x1, 1, 47, "north", 8, 3, material="quartz", under=MARBLE)
    for i in range(8):
        z, h = 47 - i, 1 + i
        if z >= 43:
            d.box(x1, 1, z, x1 + 2, h - 1, z, MARBLE) if h > 1 else None
            d.box(rail, 1, z, rail, h, z, TILE if h > 1 else MARBLE)
        else:
            d.box(rail, h - 1, z, rail, h, z, MARBLE)
        d.set(rail, h, z, MARBLE)
        d.set(rail, h + 1, z, "trim_wall")
    d.box(rail, 1, 42, rail, 5, 42, MARBLE)
    d.set(rail, 2, 47, "trim")
    d.set(rail, 3, 47, LAMP)
d.box(18, F1, 39, 20, F1, 39, "polished_diorite")
d.box(43, F1, 39, 45, F1, 39, "polished_diorite")
for x in (17, 46):
    d.clear(x, 1, 40, x, 3, 41)                                      # Passages to the wings
    d.clear(x, 1, 48, x, 5, 50)                                      # Ticket hall; flowers and papers
    d.set(x, 5, 48, stairs("quartz", "north", top=True))
    d.set(x, 5, 50, stairs("quartz", "south", top=True))
    d.clear(x, F1 + 1, 36, x, F1 + 3, 37)                            # Lounge, control room; restaurant

# The information desk under its clock
KX, KZ = 32, 45
for x in range(KX - 2, KX + 3):
    for z in range(KZ - 2, KZ + 3):
        a, b = x - KX, z - KZ
        if max(abs(a), abs(b)) == 2 and abs(a) + abs(b) < 4:
            facing = "east" if a == -2 else "west" if a == 2 else "south" if b == -2 else "north"
            d.set(x, 1, z, stairs("dark_oak", facing, top=True))
d.clear(KX - 1, 1, KZ + 2, KX - 1, 1, KZ + 2)
d.set(KX - 1, 1, KZ + 2, "dark_oak_fence_gate[facing=north,open=true]")
d.box(KX, 1, KZ, KX, 3, KZ, "dark_oak_planks")
d.set(KX, 1, KZ, "chiseled_bookshelf[facing=south]")
d.box(KX - 1, 4, KZ - 1, KX + 1, 4, KZ + 1, "dark_oak_slab[type=top]")
d.box(KX - 1, 5, KZ - 1, KX + 1, 7, KZ + 1, "dark_oak_planks")
for side, (dx, dz) in SIDES.items():
    small_clock(side, KX + dx * 2, 6, KZ + dz * 2)
d.box(KX - 1, 8, KZ - 1, KX + 1, 8, KZ + 1, "waxed_cut_copper_slab[type=bottom]")
d.set(KX, 8, KZ, LAMP)
d.set(KX, 9, KZ, "waxed_cut_copper_slab[type=bottom]")
d.set(KX - 1, 2, KZ - 2, "bell[attachment=floor,facing=north]")
d.set(KX + 2, 2, KZ, "white_carpet")
d.set(KX + 1, 2, KZ + 2, "potted_white_tulip")
d.set(KX - 1, 1, KZ - 1, "loot:office[facing=south]")

# The departures board. Letters fell off it one by one; only the last train still has its lamp
ROWS = ["## #### ##  #", "## ###### # #", "## ### ###  #", "## #####    #", "## ## ####  #", "## #######  #"]
d.box(24, 13, 37, 39, 20, 37, "dark_oak_planks")
d.box(24, 13, 38, 39, 20, 38, BLACK)
for x in range(23, 41):
    for y in (12, 21):
        d.box(x, y, 37, x, y, 38, "waxed_cut_copper")
d.box(23, 13, 37, 23, 20, 38, "waxed_cut_copper")
d.box(40, 13, 37, 40, 20, 38, "waxed_cut_copper")
for i, row in enumerate(ROWS):
    y = 19 - i
    for j, dot in enumerate(row):
        if dot == "#" and (i * 7 + j * 5) % 11:
            d.set(25 + j, y, 39, "pale_oak_button[face=wall,facing=south]" if j > 2 and j < 11 else "birch_button[face=wall,facing=south]")
    d.set(39, y, 38, "red_concrete" if i != 5 else "lime_concrete")
d.box(24, 20, 38, 38, 20, 38, "yellow_terracotta")
for x in (26, 37):
    for y in range(22, 28):
        if d.get(x, y, 38) is None:
            d.set(x, y, 38, "iron_chain[axis=y]")
# A half-round window over it, towards the glass of the shed
for x in range(20, 44):
    for y in range(14, 28):
        a = x - HALL
        far = math.hypot(a, (y - 14) * 1.05)
        if far <= 10 and y < barrel(x) - 2:
            d.set(x, y, 34, "trim_wall" if abs(a) in (3.5, 7.5) else PANE)
        elif far <= 11.2 and y < barrel(x) - 1:
            d.set(x, y, 34, MARBLE)
d.box(20, 13, 34, 43, 13, 34, "trim")
d.box(18, F1 + 1, 34, 45, F1 + 1, 34, TILE)

# Benches back to back, a line for the barrier, and what the last crowd left behind
for x in (25, 38):
    d.box(x, 1, 43, x, 1, 47, stairs("dark_oak", "east"))
    d.box(x + 1, 1, 43, x + 1, 1, 47, stairs("dark_oak", "west"))
    for z in (42, 48):
        d.box(x, 1, z, x + 1, 1, z, MARBLE)
        d.set(x, 2, z, "potted_fern")
for x, z in ((24, 45), (27, 46), (40, 43), (40, 44), (37, 47), (28, 41), (29, 41), (29, 40), (35, 41), (34, 39), (24, 41), (39, 40), (23, 38), (40, 38)):
    case(x, 1, z)
case(29, 2, 41, 2)
case(40, 2, 44, 1)
for x in (28, 35):                                                   # Ticket control at the foot of the middle steps
    d.box(x, 1, 37, x, 1, 38, "iron_bars")
    d.set(x, 2, 38, LAMP)
d.box(30, 1, 37, 30, 1, 37, POST)
d.box(33, 1, 37, 33, 1, 37, POST)
d.set(34, 1, 38, stairs("dark_oak", "south", top=True))
chandelier(25, 46, 18, 27)
chandelier(38, 46, 18, 27)

for z, behind in ((35, 34), (51, 52)):                                # Plaster on the end walls
    for x in range(18, 46):
        for y in range(9, 30):
            if d.get(x, y, behind) == "wall" and d.get(x, y, z) is None and y < barrel(x):
                d.set(x, y, z, MARBLE)
for x in (18, 19, 20, 43, 44, 45):
    for y in range(16, 26):
        if d.get(x, y, 51) in ("wall", "accent", "trim", "foundation"):
            d.set(x, y, 51, "gold_block" if y == 18 else MARBLE)

# ---- The gallery
for x in (23, 40):
    bench(x, 35, x + 1, 35, F1 + 1, "south", "dark_oak")
for x in (22, 25, 39, 42):
    d.set(x, F1 + 1, 35, MARBLE)
    d.set(x, F1 + 2, 35, "potted_azalea_bush" if x in (22, 42) else "potted_fern")
d.set(28, F1 + 1, 39, "iron_block")                                   # A pair of coin telescopes for watching the crowd
d.set(28, F1 + 2, 39, "lightning_rod[facing=south]")
d.set(35, F1 + 1, 39, "iron_block")
d.set(35, F1 + 2, 39, "lightning_rod[facing=south]")

# ------------------------------------------------------------------------------------------------ The bridge over the trains

d.clear(30, F1 + 1, 34, 33, F1 + 3, 34)
d.box(29, F1, 10, 34, F1, 33, "paving")
d.box(29, F1, 10, 29, F1, 34, "trim")
d.box(34, F1, 10, 34, F1, 34, "trim")
for z in range(10, 34):
    for x in (29, 34):
        d.set(x, F1 + 1, z, "iron_bars")
for x, z in ((29, 24), (34, 24), (34, 17)):                           # Gates for the men who walked the roofs of the trains
    d.set(x, F1 + 1, z, "wood_fence_gate[facing=east,open=false]")
for z in (27, 20, 21, 15):                                            # Brackets and posts where there is room for them
    for x in (29, 34):
        d.set(x, F1 - 1, z, stairs("trim", "north" if z in (20, 27) else "south", top=True)) if z != 21 else None
for x in (29, 34):
    d.box(x, 3, 28, x, F1 - 1, 28, "trim_wall")
    d.box(x, 3, 14, x, F1 - 1, 14, "trim_wall")
    d.box(x, 1, 21, x, F1 - 1, 21, "trim_wall")
d.box(30, F1 + 1, 10, 33, F1 + 1, 10, "iron_bars")
d.clear(29, F1 + 1, 11, 29, F1 + 1, 12)
d.clear(34, F1 + 1, 11, 34, F1 + 1, 12)
d.flight(23, DECK + 1, 11, "east", 6, 2, material="trim", under="trim")
d.flight(40, DECK + 1, 12, "west", 6, 2, material="trim", under="trim")
for i in range(6):
    for x in (23 + i, 40 - i):
        for z in (10, 13):
            h = DECK + 1 + i
            d.set(x, h, z, "trim")
            d.set(x, h + 1, z, "iron_bars")
            if i == 3:
                d.box(x, 3, z, x, h - 1, z, "trim_wall")
# The station clock hangs in an arch over the middle of the bridge
for x, side in ((29, "west"), (34, "east")):
    clock(side, x, 21, F1 + 4, 2, rim="trim")
for z in (18, 24):
    d.box(29, F1 + 2, z, 29, F1 + 3, z, "trim_wall")
    d.box(34, F1 + 2, z, 34, F1 + 3, z, "trim_wall")
d.box(30, F1 + 7, 20, 33, F1 + 7, 22, "roof_slab[type=bottom]")
d.box(31, F1 + 6, 21, 32, F1 + 6, 21, LAMP)
d.box(30, F1 + 6, 21, 30, F1 + 6, 21, "trim")
d.box(33, F1 + 6, 21, 33, F1 + 6, 21, "trim")

# ------------------------------------------------------------------------------------------------ Platforms

# Travel posters on the far wall: a mountain, a sailing boat, a lighthouse, the desert, a bridge, a forest at night
POSTERS = [
    ("bbbb", "bwbb", "wgwb", "gggg"), ("yyyy", "ywwy", "yrry", "cccc"), ("cccr", "cccw", "cccr", "bggw"),
    ("oooo", "owoo", "yyoo", "yyyy"), ("cccc", "rrrr", "rccr", "bbbb"), ("kkwk", "kgkk", "gggk", "ggkg"),
]
COLOURS = {"b": "blue_concrete", "w": WHITE, "g": "green_concrete", "y": "yellow_concrete", "r": "red_concrete", "c": "light_blue_concrete", "o": "orange_concrete", "k": BLACK}
for i, x in enumerate(list(RIBS)[:-1]):
    if i % 2:
        for row, line in enumerate(POSTERS[i // 2]):
            for a, dot in enumerate(line):
                d.set(x + 1 + a, 8 - row, 2, COLOURS[dot])
                d.set(x + 1 + a, 8 - row, 1, "wall")
        d.box(x + 1, 4, 3, x + 4, 4, 3, slab("trim"))
        d.box(x + 1, 9, 3, x + 4, 9, 3, slab("trim", top=True))

for x in (17, 44, 52):                                                # Benches and lamps on platform 2
    bench(x, 11, x + 2, 11, 3, "north")
    bench(x, 12, x + 2, 12, 3, "south")
for x in (10, 48):
    d.box(x, 3, 12, x, 6, 12, "trim_wall")
    d.set(x, 7, 12, LAMP)
    d.set(x, 8, 12, slab("trim"))
    d.set(x - 1, 6, 12, "wood_trapdoor[facing=west,half=top,open=false]")
    d.set(x + 1, 6, 12, "wood_trapdoor[facing=east,half=top,open=false]")
# A paper kiosk on platform 2
d.box(12, 3, 10, 15, 6, 14, lambda x, y, z: "green_terracotta" if (x in (12, 15) or z in (10, 14)) and y < 6 else None)
d.clear(13, 4, 14, 14, 5, 14)
d.box(13, 3, 14, 14, 3, 14, stairs("wood", "north", top=True))
d.set(13, 4, 14, "white_carpet")
d.box(15, 3, 12, 15, 4, 12, "air")
d.box(11, 6, 9, 16, 6, 15, slab("roof"))
d.box(12, 6, 10, 15, 6, 14, "roof")
d.set(13, 3, 11, "bookshelf")
d.set(14, 3, 11, "bookshelf")
d.set(13, 4, 11, "chiseled_bookshelf[facing=south]")
d.set(13, 5, 12, LAMP)
d.set(11, 3, 11, "lectern[facing=west]")
trolley(36, 14, 3, load=3)
trolley(53, 14, 3, load=2)

# Platform 1: along the wall
for x in (9, 14, 48, 54):
    bench(x, 33, x + 1, 33, 3, "north")
    d.set(x - 1, 3, 33, "trim")
    d.set(x + 2, 3, 33, "trim")
    d.set(x - 1, 4, 33, "potted_fern")
for x in (12, 18, 45, 51):
    d.set(x, 3, 33, "trim_wall")
    d.set(x, 4, 33, "trim_wall")
    d.set(x, 5, 33, LAMP)
trolley(16, 31, 3, load=3)
trolley(46, 30, 3, load=3)
for i, x in enumerate((36, 37, 38, 39, 40, 41)):                      # A queue of luggage without its people
    case(x, 3, 28 + (i % 2), i)
# Doctors stood here: two tables, a curtain, a pile of masks
for x in (21, 24):
    d.box(x, 3, 30, x, 5, 32, "white_stained_glass_pane")
d.box(22, 3, 32, 23, 3, 32, "smooth_quartz_slab[type=top]")
d.set(22, 4, 32, "white_carpet")
d.set(23, 4, 32, "brewing_stand")
d.set(22, 3, 30, stairs("quartz", "north"))
d.loot(23, 3, 33, "medical", "north")
# Candles and flowers against the wall, for those who left and those who did not
for x, what in ((56, "white_candle[candles=4,lit=false]"), (57, "red_candle[candles=3,lit=false]"), (21, "white_candle[candles=3,lit=false]")):
    d.set(x, 3, 33 if x > 30 else 28, what)
for x, y, what in ((44, 3, "poppy"), (43, 3, "white_candle[candles=2,lit=false]"), (42, 3, "red_candle[candles=4,lit=false]"), (41, 3, "white_candle[candles=1,lit=false]")):
    d.set(x, y, 33, "potted_poppy" if what == "poppy" else what)
for x in range(41, 45):                                              # Slips of paper pinned over them
    for y in (4, 5, 6):
        if (x * 3 + y * 5) % 4:
            d.set(x, y, 33, "birch_button[face=wall,facing=north]" if (x + y) % 3 else "pale_oak_button[face=wall,facing=north]")

# The home under platform 2. Its way in is a gap beside the far track
d.dig(28, -2, 10, 38, -2, 14)
d.box(28, -2, 10, 38, -2, 14, "floor")
d.box(28, -1, 10, 38, 1, 14, "air")
d.clear(28, 1, 10, 38, 1, 14)
for x in range(28, 39):
    for y in (-1, 0, 1):
        for z in (9, 15):
            d.set(x, y, z, "accent")
        if x in (28, 38):
            d.box(x, y, 9, x, y, 15, "accent")
d.set(36, 0, 8, "air")
d.set(36, -1, 8, "gravel")
d.dig(36, 0, 9, 36, 0, 9)
d.clear(36, 1, 9, 36, 1, 9)
d.set(36, -1, 9, "stone_bricks")
d.set(36, -1, 10, stairs("wood", "north"))
d.set(37, 1, 8, "barrel[facing=up]")
d.bed(30, -1, 13, "west", "orange")
d.bed(30, -1, 11, "west", "gray")
d.set(29, -1, 12, "wood_slab[type=top]")
d.set(29, 0, 12, "white_candle[candles=2,lit=false]")
d.box(31, -1, 11, 34, -1, 13, "red_carpet")
d.set(32, -1, 12, "wood_fence")
d.set(32, 0, 12, "wood_pressure_plate")
d.set(33, -1, 12, stairs("wood", "east"))
d.set(37, -1, 14, "furnace[facing=north]")
d.set(36, -1, 14, "barrel[facing=up]")
d.set(35, -1, 14, "bookshelf")
d.set(35, 0, 14, "potted_dead_bush")
d.set(34, -1, 14, "loot:home[facing=north]")
d.set(31, -1, 14, "bookshelf")
d.set(31, 0, 14, "carved_pumpkin[facing=north]")
d.set(29, 1, 10, "cobweb")
d.set(33, 1, 12, LAMP)

# ------------------------------------------------------------------------------------------------ West wing, ground floor

d.box(3, 1, 39, 16, 7, 39, CREAM)                                     # The passage and its walls
d.box(3, 1, 42, 16, 7, 42, CREAM)
tiles(3, 40, 16, 41, 0, WHITE, GREY)
d.box(9, 1, 35, 9, 7, 38, CREAM)
tiles(3, 35, 8, 38, 0, WHITE, "light_blue_concrete")
lining(3, 35, 8, 38, 0, 7, WHITE, "light_blue_terracotta")
doors(7, 39, 0, "north")
for x in (4, 6):                                                      # Washrooms
    d.box(x + 1, 1, 35, x + 1, 3, 36, "light_blue_terracotta")
    d.set(x, 1, 36, stairs("quartz", "south"))
    d.set(x, 1, 36, "wood_trapdoor[facing=south,half=bottom,open=true]")
    d.set(x, 1, 35, stairs("quartz", "north"))
    d.clear(x, 1, 36, x, 1, 36)
for x in (4, 5):
    d.set(x, 1, 38, "water_cauldron[level=1]")
    d.set(x, 2, 38, "tripwire_hook[facing=north]")
    d.set(x, 3, 38, "light_gray_stained_glass")
d.set(6, 7, 37, LAMP)
tiles(10, 35, 16, 38, 0, "gray_concrete", GREY)                      # Left luggage
lining(10, 35, 16, 38, 0, 7, CREAM, "orange_terracotta")
doors(15, 39, 0, "north", open=True)
d.box(10, 1, 37, 13, 1, 37, stairs("dark_oak", "north", top=True))
d.box(14, 1, 37, 14, 1, 37, "dark_oak_fence_gate[facing=north,open=true]")
d.box(10, 2, 37, 10, 2, 37, "bell[attachment=floor,facing=north]")
for x in range(10, 15):                                              # Racks of trunks, floor to ceiling
    for y in (1, 2, 4, 5):
        if (x * 3 + y) % 5:
            case(x, y, 35, x + y)
    d.set(x, 3, 35, "wood_slab[type=bottom]")
d.box(16, 1, 35, 16, 5, 36, "barrel[facing=west]")
d.set(16, 1, 36, "loot:home[facing=west]")
d.set(15, 7, 37, LAMP)
d.set(12, 7, 37, LAMP)
for x in (6, 12):
    d.set(x, 7, 40, LAMP)
d.set(4, 1, 41, "potted_fern")
bench(9, 41, 11, 41, 1, "north", "dark_oak")

# Ticket office and ticket hall
d.box(3, 0, 43, 16, 0, 45, "floor")
tiles(3, 47, 16, 51, 0, MARBLE, "polished_diorite")
d.box(5, 0, 49, 16, 0, 49, "red_terracotta")
lining(3, 47, 16, 51, 0, 7, MARBLE, TILE)
d.box(3, 1, 46, 16, 7, 46, "dark_oak_planks")
for x in range(3, 17):
    if x in (3, 6, 9, 12, 15, 16):
        d.box(x, 1, 47, x, 5, 47, "stripped_dark_oak_log[axis=y]") if x != 16 else None
        d.set(x, 6, 47, "gold_block") if x != 16 else None
    else:
        d.set(x, 1, 47, stairs("dark_oak", "north", top=True))
        d.set(x, 2, 46, "iron_bars" if x % 3 == 1 else "air")
        d.set(x, 3, 46, "iron_bars")
        d.set(x, 1, 45, "dark_oak_slab[type=top]")
    d.set(x, 5, 47, "yellow_terracotta") if x % 3 else None
    d.set(x, 7, 47, "dark_oak_slab[type=top]")
for x in (5, 8, 11, 14):
    d.set(x, 2, 45, "polished_blackstone_button[face=floor,facing=north]")
d.set(4, 5, 47, LAMP)
d.set(7, 5, 47, "red_concrete")
d.set(10, 5, 47, "red_concrete")
d.set(13, 5, 47, LAMP)
for x in (5, 10, 14):
    d.set(x, 1, 44, stairs("dark_oak", "north"))
d.box(3, 1, 43, 8, 2, 43, "chiseled_bookshelf[facing=south]")
d.box(10, 1, 43, 10, 2, 43, "iron_block")                             # The safe
d.set(11, 1, 43, "loot:office[facing=south]")
d.box(12, 1, 43, 12, 3, 43, "barrel[facing=south]")
doors(14, 42, 0, "south")
d.set(9, 7, 44, LAMP)
for x in (6, 9, 12):                                                 # Brass posts and rope
    d.set(x, 1, 49, "iron_bars[east=false,north=false,south=false,west=false]")
for x in (7, 8, 10, 11):
    d.set(x, 1, 49, "iron_chain[axis=x]")
d.box(3, 1, 48, 3, 2, 48, "red_concrete")                             # Machines that sell platform tickets
d.box(3, 1, 50, 3, 2, 50, "red_concrete")
for z in (48, 50):
    d.set(3, 3, z, "smooth_quartz_slab[type=bottom]")
    d.set(4, 2, z, "stone_button[face=wall,facing=east]")
bench(6, 51, 7, 51, 1, "north", "dark_oak")
bench(12, 51, 13, 51, 1, "north", "dark_oak")
case(8, 1, 51)
case(14, 1, 51, 2)
for x in (6, 13):
    chandelier(x, 49, 6, 7)

# ------------------------------------------------------------------------------------------------ East wing, ground floor

tiles(47, 35, 60, 42, 0, BLACK, WHITE)                               # The cafe
lining(47, 35, 60, 42, 0, 7, "yellow_terracotta", "dark_oak_planks")
d.box(56, 1, 36, 56, 1, 39, stairs("dark_oak", "east", top=True))
d.set(56, 1, 40, "dark_oak_fence_gate[facing=west,open=true]")
d.set(56, 1, 41, stairs("dark_oak", "east", top=True))
for z, what in ((36, "cake"), (37, "brewing_stand"), (39, "glass"), (41, "potted_oxeye_daisy")):
    d.set(56, 2, z, what)
for z in (36, 37, 38, 39):
    d.set(55, 1, z, "dark_oak_fence") if z % 2 == 0 else None
    d.set(55, 2, z, "red_carpet") if z % 2 == 0 else None
d.box(60, 1, 36, 60, 1, 37, "smoker[facing=west]")
d.set(60, 1, 38, "water_cauldron[level=2]")
d.set(60, 2, 38, "tripwire_hook[facing=west]")
d.set(60, 1, 39, "barrel[facing=up]")
d.loot(60, 1, 41, "kitchen", "west")
d.box(59, 1, 42, 60, 1, 42, "barrel[facing=up]")
for z in (36, 37, 39):
    d.set(60, 4, z, "dark_oak_trapdoor[facing=west,half=top,open=false]")
    d.set(60, 5, z, ("green", "white", "brown")[z % 3] + "_candle[candles=" + str(z % 4 + 1) + ",lit=false]")
for x, z in ((48, 36), (52, 36), (50, 39), (53, 41), (48, 42)):
    if x == 53:
        continue
    table(x + 1, 1, z, "birch_pressure_plate" if x != 52 else "potted_cornflower")
    d.set(x, 1, z, stairs("crimson", "west"))
    d.set(x + 2, 1, z, stairs("crimson", "east"))
for x, z in ((50, 38), (54, 38), (58, 38)):
    chandelier(x, z, 5, 7)

# Flowers and papers
tiles(47, 44, 50, 51, 0, "green_terracotta", "white_terracotta")
lining(47, 44, 50, 51, 0, 7, WHITE, "green_terracotta")
FLOWERS = ["poppy", "dandelion", "blue_orchid", "allium", "azure_bluet", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip", "oxeye_daisy", "cornflower", "lily_of_the_valley"]
for i, z in enumerate(range(44, 48)):
    d.set(50, 1, z, stairs("wood", "east"))
    d.set(50, 2, z, "potted_" + FLOWERS[i])
for i, x in enumerate((47, 48, 49)):
    d.set(x, 1, 51, "composter")
    d.set(x, 2, 51, "potted_" + FLOWERS[i + 5])
d.set(48, 1, 44, "bookshelf")
d.set(47, 1, 44, "bookshelf")
d.set(47, 2, 44, "lectern[facing=south]")
d.set(48, 2, 44, "chiseled_bookshelf[facing=south]")
d.box(47, 1, 46, 48, 1, 46, stairs("wood", "south", top=True))
d.set(48, 2, 46, "potted_red_tulip")
d.set(49, 1, 44, "loot:shop[facing=south]")
d.set(49, 7, 48, LAMP)

# ------------------------------------------------------------------------------------------------ First floor

RUGS = []


def carpet(*rug):
    """x1, z1, x2, z2, floor, colour and perhaps the colour of its border. Laid last, round the furniture."""
    RUGS.append(rug)


def lay():
    for x1, z1, x2, z2, y, middle, border in RUGS:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if d.get(x, y + 1, z) is None and d.get(x, y, z) is not None and not split(d.get(x, y, z))[0].endswith(("_stairs", "_slab")):
                    d.set(x, y + 1, z, (border if x in (x1, x2) or z in (z1, z2) else middle) + "_carpet")


for level in (F1, F2):                                               # The stair hall in the west wing
    d.box(12, level + 1, 35, 12, level + 4, 51, CREAM)
    d.box(3, level + 1, 44, 11, level + 4, 44, CREAM)
d.flight(16, F1 + 1, 39, "south", 5, 2, material="wood", under="wood")
d.box(14, F2 + 1, 38, 16, F2 + 1, 38, "wood_fence")
d.box(14, F2 + 1, 38, 14, F2 + 1, 43, "wood_fence")
carpet(13, 35, 14, 51, F1, "red", "red")
carpet(13, 35, 13, 51, F2, "green", "green")
doors(12, 37, F1, "west", 2, open=True)
doors(12, 47, F1, "west")
doors(12, 40, F2, "west")
doors(12, 48, F2, "west")
d.set(15, F1 + 4, 37, LAMP)
d.set(13, F1 + 4, 45, LAMP)
d.set(13, F2 + 4, 40, LAMP)
d.box(15, F1 + 1, 45, 16, F1 + 1, 45, "barrel[facing=up]")
bench(15, 51, 16, 51, F1 + 1, "north", "dark_oak")
d.box(16, F1 + 1, 47, 16, F1 + 2, 49, "chiseled_bookshelf[facing=west]")

# The first-class lounge, its windows on the trains
lining(3, 35, 11, 43, F1, 4, "green_terracotta", "dark_oak_planks")
carpet(4, 36, 10, 42, F1, "red", "yellow")
d.box(3, F1 + 1, 39, 3, F1 + 4, 41, "polished_granite")               # Fireplace
d.set(3, F1 + 1, 40, "campfire[lit=false,facing=east]")
d.set(3, F1 + 2, 40, "iron_bars")
d.box(4, F1 + 3, 39, 4, F1 + 3, 41, "polished_granite_slab[type=top]")
d.set(4, F1 + 4, 39, "white_candle[candles=3,lit=false]")
d.set(4, F1 + 4, 41, "decorated_pot[facing=east]")
for z, facing in ((38, "south"), (42, "north")):
    d.box(5, F1 + 1, z, 6, F1 + 1, z, stairs("crimson", opposite(facing)))
d.set(6, F1 + 1, 40, "dark_oak_slab[type=top]")
d.set(6, F1 + 2, 40, "potted_red_tulip")
d.box(9, F1 + 1, 42, 11, F1 + 1, 42, "polished_blackstone_stairs[facing=south,half=top]")   # A grand piano
d.box(9, F1 + 1, 43, 11, F1 + 1, 43, "note_block")
d.box(9, F1 + 2, 43, 11, F1 + 2, 43, "black_carpet")
d.set(10, F1 + 1, 41, "dark_oak_slab[type=bottom]")
for x in (4, 5, 8, 9):
    d.set(x, F1 + 1, 35, stairs("crimson", "south"))
table(6, F1 + 1, 35, "dark_oak_pressure_plate")
d.set(11, F1 + 1, 35, "potted_flowering_azalea_bush")
d.set(11, F1 + 1, 40, "bookshelf")
d.set(11, F1 + 2, 40, "bookshelf")
for x, z in ((5, 40), (9, 38)):
    d.set(x, F1 + 4, z, LAMP)

# The control room: every train in the country on one wall
tiles(3, 45, 11, 51, F1, "light_gray_concrete", "white_concrete")
lining(3, 45, 11, 51, F1, 4, WHITE, "cyan_terracotta")
d.box(3, F1 + 1, 45, 11, F1 + 4, 45, BLACK)
PLAN = ["rrrrkkkyy", "kkkrkyyyk", "bbbLbLbbb", "kkkgkkkgg"]
SHADES = {"r": "red_concrete", "k": BLACK, "y": "yellow_concrete", "b": "light_blue_concrete", "g": "lime_concrete", "L": LAMP}
for row, line in enumerate(PLAN):
    for a, dot in enumerate(line):
        d.set(3 + a, F1 + 4 - row, 45, SHADES[dot])
for a in (4, 7, 10):
    d.set(a, F1 + 3, 46, "polished_blackstone_button[face=wall,facing=south]")
for x in range(4, 10):
    d.set(x, F1 + 1, 48, stairs("polished_andesite", "south", top=True))
for x, what in ((4, "lever[face=floor,facing=north]"), (5, "lever[face=floor,facing=north]"), (6, "stone_button[face=floor,facing=north]"), (7, "lever[face=floor,facing=north]"), (8, "daylight_detector"), (9, "white_carpet")):
    d.set(x, F1 + 2, 48, what)
for x in (5, 8):
    d.set(x, F1 + 1, 49, stairs("polished_blackstone", "south"))
d.loot(3, F1 + 1, 51, "office", "east")
d.box(11, F1 + 1, 50, 11, F1 + 2, 51, "iron_block")
d.set(10, F1 + 1, 51, "potted_cactus")
for x in (5, 9):
    d.set(x, F1 + 4, 48, LAMP)

# The restaurant over the cafe
lining(47, 35, 60, 42, F1, 4, "light_blue_terracotta", "smooth_quartz")
d.box(47, F1, 35, 60, F1, 42, "birch_planks")
carpet(48, 36, 59, 41, F1, "blue", "light_blue")
for x in (49, 53, 57):
    for z in (36, 40):
        if (x, z) == (53, 40):
            continue
        d.set(x, F1 + 1, z, "quartz_slab[type=top]")
        d.set(x + 1, F1 + 1, z, "quartz_slab[type=top]")
        d.set(x, F1 + 2, z, "white_carpet")
        d.set(x + 1, F1 + 2, z, "white_candle[candles=2,lit=false]" if (x + z) % 3 else "potted_pink_tulip")
        d.set(x - 1, F1 + 1, z, stairs("dark_oak", "west"))
        d.set(x + 2, F1 + 1, z, stairs("dark_oak", "east"))
d.set(58, F1 + 2, 40, "cake[bites=3]")                                # One table was still being served
d.box(54, F1 + 1, 41, 56, F1 + 1, 41, stairs("dark_oak", "south", top=True))
d.box(54, F1 + 1, 42, 56, F1 + 3, 42, "bookshelf")
d.set(55, F1 + 2, 42, "chiseled_bookshelf[facing=north]")
d.set(54, F1 + 2, 41, "brewing_stand")
d.box(57, F1 + 1, 42, 57, F1 + 4, 42, "smooth_quartz")
for x, z in ((50, 38), (55, 38), (58, 38)):
    chandelier(x, z, F1 + 4, F1 + 4)
d.clear(52, F1 + 1, 43, 53, F1 + 3, 43)
doors(52, 43, F1, "south", 2, open=True)
d.set(52, F1 + 3, 43, "trim")
d.set(53, F1 + 3, 43, "trim")
# Its kitchen, with a hatch
tiles(47, 44, 50, 51, F1, WHITE, "light_gray_concrete")
lining(47, 44, 50, 51, F1, 4, WHITE)
doors(48, 43, F1, "south")
d.box(47, F1 + 1, 46, 47, F1 + 1, 49, "smoker[facing=east]")
d.set(47, F1 + 1, 47, "blast_furnace[facing=east]")
d.box(47, F1 + 3, 46, 47, F1 + 3, 49, "iron_trapdoor[facing=east,half=top,open=false]")
d.set(47, F1 + 1, 50, "water_cauldron[level=3]")
d.box(50, F1 + 1, 45, 50, F1 + 1, 49, "quartz_slab[type=top]")
d.set(50, F1 + 2, 46, "melon")
d.set(50, F1 + 2, 48, "decorated_pot[facing=west]")
d.loot(49, F1 + 1, 51, "kitchen", "north")
d.set(50, F1 + 1, 51, "barrel[facing=up]")
d.set(48, F1 + 4, 47, LAMP)

# ------------------------------------------------------------------------------------------------ Second floor

# Lost property. Nobody ever threw anything away
lining(3, 35, 11, 43, F2, 4, CREAM)
ODD = ["brown_shulker_box", "decorated_pot[facing=south]", "bell[attachment=floor,facing=north]", "red_shulker_box", "jukebox", "skeleton_skull[rotation=9]", "carved_pumpkin[facing=south]", "cyan_shulker_box", "note_block", "potted_cactus", "anvil[facing=north]",
       "barrel[facing=up]", "chiseled_bookshelf[facing=south]", "pink_wool", "loom[facing=south]", "dragon_head[rotation=7]", "yellow_shulker_box", "sponge", "target", "lightning_rod[facing=up]", "cauldron", "purple_shulker_box", "hay_block[axis=x]", "honeycomb_block", "tnt"]
n = 0
for z in (36, 39, 42):
    for x in range(4, 10):
        d.set(x, F2 + 1, z, ODD[n % len(ODD)])
        d.set(x, F2 + 2, z, "wood_slab[type=bottom]")
        d.set(x, F2 + 3, z, ODD[(n * 7 + 3) % len(ODD)] if n % 4 != 2 else None)
        n += 1
for i, z in enumerate((36, 37, 38)):                                  # Umbrellas on their pegs
    d.set(11, F2 + 3, z, "iron_chain[axis=y]")
    d.set(11, F2 + 2, z, ("black_wool", "red_wool", "blue_wool")[i])
    d.set(11, F2 + 1, z, "iron_bars[east=false,north=false,south=false,west=false]")
d.loot(3, F2 + 1, 43, "treasure", "east")
for x in (5, 9):
    d.set(x, F2 + 4, 40, LAMP)

# The crews' bunks. Six slept here; four beds are made
lining(3, 45, 11, 51, F2, 4, "light_blue_terracotta", "white_terracotta")
for i, (x, colour) in enumerate(((3, "white"), (5, "white"), (7, "light_gray"), (9, "white"))):
    d.bed(x, F2 + 1, 46, "north", colour)
    d.set(x + 1, F2 + 1, 45, "barrel[facing=up]")
    d.set(x + 1, F2 + 2, 45, ("white_candle[candles=1,lit=false]", "potted_dandelion", "white_carpet", "red_carpet")[i])
d.bed(3, F2 + 1, 50, "south", "light_gray")
d.bed(5, F2 + 1, 50, "south", "white")
d.set(9, F2 + 1, 50, "wood_fence")
d.set(9, F2 + 2, 50, "wood_pressure_plate")
d.set(8, F2 + 1, 50, stairs("wood", "west"))
d.set(10, F2 + 1, 50, stairs("wood", "east"))
d.set(11, F2 + 1, 51, "loot:home[facing=west]")
d.set(7, F2 + 4, 48, LAMP)
for z in range(45, 51, 2):                                           # Lockers
    d.box(16, F2 + 1, z, 16, F2 + 2, z, "iron_block")
    d.set(15, F2 + 2, z, "stone_button[face=wall,facing=west]")
d.set(16, F2 + 1, 51, "water_cauldron[level=1]")
d.set(13, F2 + 1, 35, "barrel[facing=up]")
d.set(16, F2 + 1, 36, "bookshelf")
d.set(15, F2 + 1, 35, "crafting_table")
# Up to the roof
for y in range(F2 + 1, TOP + 6):
    d.set(12, y, 45, CREAM if y < TOP else "wall")
    d.set(13, y, 45, "ladder[facing=east]")
d.clear(13, TOP + 6, 44, 13, TOP + 6, 46)
d.clear(14, TOP + 5, 45, 14, TOP + 6, 45)
d.set(12, TOP + 5, 45, "flat_roof")
d.box(7, TOP + 6, 40, 9, TOP + 7, 42, "wood")                          # Pigeons
d.box(7, TOP + 7, 40, 9, TOP + 7, 40, "wood_fence")
d.box(7, TOP + 7, 42, 9, TOP + 7, 42, "wood_fence")
d.set(8, TOP + 6, 41, "hay_block[axis=x]")
d.set(8, TOP + 7, 41, "air")
d.box(6, TOP + 8, 39, 10, TOP + 8, 43, slab("roof"))
d.set(8, TOP + 8, 41, "roof")
d.set(10, TOP + 6, 47, stairs("wood", "north"))
d.set(9, TOP + 6, 47, "barrel[facing=up]")

# ---- The model railway club: the city as it was, one block for a street
d.box(47, F2, 35, 60, F2, 42, "light_gray_wool")
lining(47, 35, 60, 42, F2, 4, WHITE, "cyan_terracotta")
TX, TZ = (49, 58), (37, 40)
Y = F2 + 1
d.box(49, Y, 37, 58, Y, 40, "dark_oak_planks")
for x in range(49, 59):
    for z in range(37, 41):
        edge = x in (49, 58) or z in (37, 40)
        if edge:
            shape = "south_east" if (x, z) == (49, 37) else "south_west" if (x, z) == (58, 37) else "north_east" if (x, z) == (49, 40) else "north_west" if (x, z) == (58, 40) else "east_west" if z in (37, 40) else "north_south"
            d.set(x, Y, z, "moss_block" if x > 52 else "grass_block")
            d.set(x, Y + 1, z, f"rail[shape={shape}]")
        else:
            d.set(x, Y, z, "green_concrete")
for x in range(49, 59):                                              # The table's wooden sides
    d.set(x, Y, 36, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
    d.set(x, Y, 41, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
for z in range(37, 41):
    d.set(48, Y, z, "dark_oak_trapdoor[facing=west,half=bottom,open=true]")
    d.set(59, Y, z, "dark_oak_trapdoor[facing=east,half=bottom,open=true]")
d.box(55, Y + 1, 38, 57, Y + 1, 39, "stone")                          # The hill behind the town, and the tunnel through it
d.set(56, Y + 2, 38, "snow_block")
d.box(57, Y + 2, 37, 58, Y + 2, 38, "stone_slab[type=bottom]")
d.box(55, Y + 2, 39, 56, Y + 2, 39, "moss_carpet")
d.set(54, Y, 38, "light_blue_concrete")                               # A lake
d.set(54, Y, 39, "light_blue_concrete")
for x, z, what in ((50, 38, "brown_candle[candles=4,lit=false]"), (50, 39, "red_candle[candles=3,lit=false]"), (51, 38, "white_candle[candles=4,lit=false]"), (51, 39, "stone_button[face=floor,facing=north]"), (52, 38, "lightning_rod[facing=up]"), (52, 39, "potted_oak_sapling"),
                   (53, 38, "gray_candle[candles=4,lit=false]"), (53, 39, "azalea")):
    d.set(x, Y + 1, z, what)
d.set(48, Y, 42, "crafting_table")
d.box(52, Y, 42, 54, Y, 42, stairs("dark_oak", "south", top=True))
d.set(53, Y + 1, 42, "lever[face=floor,facing=north]")
d.set(52, Y + 1, 42, "stone_button[face=floor,facing=north]")
d.box(56, Y, 42, 58, Y + 1, 42, "chiseled_bookshelf[facing=north]")
d.box(60, Y, 36, 60, Y, 40, stairs("dark_oak", "east"))
for x in (51, 56):
    d.set(x, F2 + 4, 38, LAMP)
    d.set(x, F2 + 4, 39, LAMP)
doors(48, 43, F2, "south", 2, open=True)                              # The club's workshop
lining(47, 44, 50, 51, F2, 4, CREAM, "spruce_planks")
d.clear(51, F2 + 1, 51, 51, F2 + 2, 51)
d.clear(50, F2 + 1, 51, 50, F2 + 4, 51)
d.door(51, F2 + 1, 51, "west", open=False)
d.box(47, F2 + 1, 46, 47, F2 + 1, 49, stairs("spruce", "west", top=True))
d.set(47, F2 + 2, 46, "grindstone[face=floor,facing=east]")
d.set(47, F2 + 2, 48, "rail[shape=north_south]")
d.set(47, F2 + 2, 49, "red_candle[candles=1,lit=false]")
d.set(50, F2 + 1, 45, "stonecutter[facing=west]")
d.set(50, F2 + 1, 46, "loot:tools[facing=west]")
d.box(50, F2 + 1, 47, 50, F2 + 2, 48, "bookshelf")
d.set(48, F2 + 4, 47, LAMP)

# ------------------------------------------------------------------------------------------------ The kitchen garden on the roof

d.box(46, TOP + 1, 34, 61, TOP + 1, 34, "trim_wall")
d.box(61, TOP + 1, 34, 61, TOP + 1, 42, "trim_wall")
d.box(47, TOP + 1, 52, 50, TOP + 1, 52, "trim_wall")
for x, z in ((61, 34), (61, 38), (53, 34), (57, 34), (49, 34)):
    d.set(x, TOP + 1, z, "trim")
    d.set(x, TOP + 2, z, slab("trim"))
d.clear(59, TOP + 1, 43, 60, TOP + 3, 43)
d.box(59, TOP + 4, 43, 60, TOP + 4, 43, "trim")
CROPS = ["wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "wheat[age=5]", "beetroots[age=3]"]
for i, z in enumerate((36, 38, 40)):
    d.box(51, TOP + 1, z, 57, TOP + 1, z, "farmland[moisture=7]")
    d.set(50, TOP + 1, z, log("wood_beam", "z"))
    d.set(58, TOP + 1, z, log("wood_beam", "z"))
    for x in range(51, 58):
        if (x * z) % 7:
            d.set(x, TOP + 2, z, CROPS[(i + (x > 54) * 3) % 5])
d.set(48, TOP + 1, 36, "water_cauldron[level=3]")
d.set(48, TOP + 1, 37, "composter")
d.set(48, TOP + 1, 39, "beehive[facing=east]")
d.box(47, TOP + 1, 45, 50, TOP + 3, 49, lambda x, y, z: log("wood_beam") if x in (47, 50) and z in (45, 49) else "glass" if x in (47, 50) or z in (45, 49) else None)
d.box(48, TOP + 1, 45, 48, TOP + 2, 45, "air")
d.gable_roof(47, 45, 50, 49, TOP + 4, ridge="z", material="wood", gable=None)
d.box(48, TOP + 5, 45, 49, TOP + 5, 49, "glass")
d.box(47, TOP + 4, 46, 47, TOP + 4, 48, "glass")
d.box(50, TOP + 4, 46, 50, TOP + 4, 48, "glass")
d.bed(49, TOP + 1, 47, "south", "green")
d.set(48, TOP + 1, 48, "loot:home[facing=north]")
d.set(49, TOP + 1, 46, "potted_red_tulip")

# ------------------------------------------------------------------------------------------------ Inside the tower

d.clear(55, 1, 53, 57, 4, 53)
doors(55, 53, 0, "north", open=True)
doors(57, 53, 0, "north")
d.set(56, 1, 53, "accent")
d.set(56, 2, 53, "accent")
d.box(56, 1, 53, 56, 2, 53, "air")
d.box(55, 3, 53, 57, 6, 53, PANE)
d.box(54, 1, 53, 54, 7, 53, "trim")
d.box(58, 1, 53, 58, 7, 53, "trim")
d.box(55, 7, 53, 57, 7, 53, "trim")
d.set(55, 6, 53, stairs("trim", "west", top=True))
d.set(57, 6, 53, stairs("trim", "east", top=True))
d.set(54, 6, 54, stairs("trim", "north", top=True))
d.set(58, 6, 54, stairs("trim", "north", top=True))
d.box(54, 7, 54, 58, 7, 55, slab("trim"))
for z in (45, 48, 51):                                               # Windows to the east street
    d.box(61, 3, z - (z > 48) + (z < 48), 61, 6, z - (z > 48) + (z < 48), PANE)
    d.set(62, 2, z - (z > 48) + (z < 48), slab("trim", top=True))
    d.set(62, 7, z - (z > 48) + (z < 48), slab("trim"))
tiles(52, 44, 60, 52, 0, "polished_andesite", "polished_diorite")
doors(53, 43, 0, "north", open=True)
d.box(55, 0, 47, 57, 0, 49, "gravel")                                # Sand box under the weights
d.walls(54, 1, 46, 58, 1, 50, "iron_bars")
d.set(54, 1, 52, "barrel[facing=up]")
d.set(52, 1, 52, "loot:tools[facing=north]")
d.set(53, 1, 52, "crafting_table")
for x, z, low in ((55, 47, 6), (57, 49, 15), (55, 49, 24)):           # The weights stopped at three heights
    d.box(x, low + 3, z, x, ROOM - 1, z, "iron_chain[axis=y]")
    d.box(x, low, z, x, low + 2, z, "waxed_exposed_copper")
for corner, y, rise in route:                                        # Rails round the well
    lane = {"SE": [(58, z) for z in range(50, 45, -1)], "NE": [(x, 46) for x in range(58, 53, -1)], "NW": [(54, z) for z in range(46, 51)], "SW": [(x, 50) for x in range(54, 59)]}[corner]
    flat = 5 - rise
    for i, (x, z) in enumerate(lane):
        h = y + 1 if i < flat else y + 1 + i - flat + 1
        if y or i > 1:
            d.set(x, h, z, "wood_fence") if d.get(x, h, z) is None else None
            if h > y + 1 and i > flat:
                d.set(x, h - 1, z, "wood_fence")

# The movement, with shafts to the four dials
d.box(54, ROOM + 1, 47, 57, ROOM + 1, 49, "dark_oak_planks")
d.box(55, ROOM + 2, 47, 56, ROOM + 3, 49, "waxed_copper_grate")
d.box(54, ROOM + 2, 48, 57, ROOM + 2, 48, "waxed_chiseled_copper")
d.box(55, ROOM + 4, 48, 56, ROOM + 4, 48, "gold_block")
d.box(56, ROOM + 5, 48, 56, ROOM + 5, 48, "waxed_chiseled_copper")
d.box(52, ROOM + 5, 48, 55, ROOM + 5, 48, "lightning_rod[facing=west]")
d.box(57, ROOM + 5, 48, 60, ROOM + 5, 48, "lightning_rod[facing=east]")
d.box(56, ROOM + 5, 44, 56, ROOM + 5, 47, "lightning_rod[facing=north]")
d.box(56, ROOM + 5, 49, 56, ROOM + 5, 52, "lightning_rod[facing=south]")
d.set(54, ROOM + 2, 47, "grindstone[face=wall,facing=north]")
d.set(57, ROOM + 2, 49, "lever[face=floor,facing=north]")
d.loot(52, ROOM + 1, 52, "treasure", "north")
d.set(53, ROOM + 1, 52, "bookshelf")
d.set(54, ROOM + 1, 52, stairs("wood", "south"))                       # The keeper's chair faces the street through the glass
d.set(55, ROOM + 1, 52, "barrel[facing=up]")
d.set(55, ROOM + 2, 52, "white_candle[candles=4,lit=false]")
for y in range(ROOM + 1, BELL + 1):
    d.set(52, y, 44, "ladder[facing=south]")
d.set(53, BELL + 1, 44, "wood_fence")
# The great bell
d.box(TX1 + 1, BELL + 7, 48, TX2 - 1, BELL + 7, 48, log("wood_beam", "x"))
d.set(56, BELL + 6, 48, "waxed_copper_block")
d.box(55, BELL + 5, 47, 57, BELL + 5, 49, "waxed_cut_copper")
d.box(55, BELL + 4, 47, 57, BELL + 4, 49, "waxed_copper_block")
for x in range(54, 59):
    for z in range(46, 51):
        a, b = x - 56, z - 48
        if max(abs(a), abs(b)) == 2 and abs(a) + abs(b) < 4:
            side = "east" if a == -2 else "west" if a == 2 else "south" if b == -2 else "north"
            d.set(x, BELL + 3, z, stairs("waxed_cut_copper", side))
        elif abs(a) + abs(b) == 2 and abs(a) == 1:
            d.set(x, BELL + 3, z, "waxed_copper_block")
d.box(56, BELL + 3, 48, 56, BELL + 4, 48, "iron_chain[axis=y]")

# ------------------------------------------------------------------------------------------------ The forecourt

for x in range(0, 64):
    for z in range(53, 64):
        if x % 6 == 1 or z in (57, 62):
            d.set(x, 0, z, "paving_2")
d.box(29, 0, 58, 34, 0, 63, "paving_2")
d.box(30, 0, 58, 33, 0, 63, "paving")
# A floral clock
FX, FZ = 10, 58
d.cylinder(FX, 0, FZ, 4.6, 0, "grass")
d.cylinder(FX, 1, FZ, 4.6, 1, slab("trim"), inner=3.8)
for x in range(FX - 4, FX + 5):
    for z in range(FZ - 4, FZ + 5):
        a, b = x - FX, FZ - z
        far = math.hypot(a, b)
        if far <= 3.8:
            hand = a == 0 and -3 <= b <= 0 or a == -b and -2 <= a < 0
            hour = (a, b) in ((0, 3), (3, 0), (-3, 0), (2, 2), (2, -2), (-2, -2), (3, 1), (1, 3), (-1, 3), (-3, 1), (3, -1), (-3, -1), (1, -3), (-1, -3))
            d.set(x, 1, z, "red_tulip" if hand else "white_tulip" if hour else "short_grass" if (a + b) % 2 else None)
            if hand:
                d.set(x, 0, z, "coarse_dirt")
# Taxis wait at the rank
d.box(42, 0, 58, 63, 0, 62, "road")
for x in range(44, 63, 6):
    d.box(x, 0, 58, x, 0, 62, WHITE)


def taxi(x, z, door=False):
    """A yellow cab, five long, facing west."""
    yellow = "yellow_concrete"
    for wx in (x + 1, x + 4):
        for wz in (z, z + 2):
            d.set(wx, 1, wz, "polished_blackstone")
    d.box(x, 1, z, x + 5, 1, z + 2, lambda a, y, c: None if d.get(a, y, c) else yellow)
    d.box(x, 1, z + 1, x, 1, z + 1, "iron_block")
    d.set(x + 5, 1, z + 1, "iron_block")
    d.box(x + 2, 2, z, x + 4, 2, z + 2, "black_stained_glass")
    d.set(x + 3, 2, z + 1, "air")
    d.box(x + 2, 3, z, x + 4, 3, z + 2, "smooth_sandstone_slab[type=bottom]")
    d.set(x + 3, 3, z + 1, LAMP)
    for wz in (z, z + 2):
        d.set(x, 1, wz, LAMP)
    d.box(x + 1, 2, z, x + 1, 2, z + 2, "smooth_sandstone_slab[type=bottom]")
    d.box(x, 2, z, x, 2, z + 2, "yellow_carpet")
    d.box(x + 5, 2, z, x + 5, 2, z + 2, "yellow_carpet")


taxi(45, 59)
taxi(55, 60)
for x in (20, 43):
    lamp_post(x, 60, height=5)
for x in (1, 62):
    lamp_post(x, 55, height=4)
# Bicycles against their rack
for x in range(18, 27, 2):
    d.set(x, 1, 62, "iron_bars[east=false,north=true,south=true,west=false]")
    d.set(x, 1, 61, "iron_bars[east=false,north=true,south=true,west=false]")
    if x in (18, 22, 24):
        d.set(x + 1, 1, 61, "iron_trapdoor[facing=east,half=bottom,open=true]")
        d.set(x + 1, 1, 62, "iron_trapdoor[facing=east,half=bottom,open=true]")
for x in (2, 16):
    d.box(x, 1, 62, x, 1, 62, "composter")
for x in range(3, 16, 5):                                            # Trees in tubs along the west wing
    d.box(x, 1, 54, x + 1, 1, 54, "trim")
    d.box(x, 2, 54, x + 1, 3, 54, "wood_leaves[persistent=true]")

lay()
d.save()
