"""A rail yard, laid out as the engines would use it.

  North-west   the roundhouse: nine stalls in a ring round the turntable
  North        oil tanks; the tracks to the rest of the world
  Middle       the coaling tower over the engine track, the water tower, the ash pit
  East         four sidings of wagons, no two alike, under a gantry crane and a footbridge; the goods shed on its dock
  South-west   the erecting shop, an engine hanging in its crane; machine shop, smithy, stores
  South        the gate with the first engine on its plinth; canteen, offices and bunks; the signal box; allotments
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, ORDER, SIDES, log, opposite, slab, split, stairs, turned

d = Design("rail_yard", "Rail yard")

LAMP = "redstone_lamp"
WHITE, BLACK, GREY, DARK = "white_concrete", "black_concrete", "light_gray_concrete", "gray_concrete"
IRON, STEEL = "polished_blackstone", "polished_deepslate"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
PANE = "glass_pane"
BASALT = "polished_basalt[axis=z]"


# ------------------------------------------------------------------------------------------------ Tools

class Pen:
    """Draws a vehicle whose nose points west at u = 0, anywhere and turned any way. v runs across it, h up."""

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
        """The same on both sides; what faces the middle on one side does so on the other."""
        self.box(u1, h1, -v, u2, h2, -v, block)
        name, _, state = block.partition("[")
        state = state.replace("facing=south", "facing=?").replace("facing=north", "facing=south").replace("facing=?", "facing=north")
        self.box(u1, h1, v, u2, h2, v, name + ("[" + state if state else ""))


def seat(x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def bench(x1, z1, x2, z2, y, facing, material="wood"):
    d.box(x1, y, z1, x2, y, z2, stairs(material, opposite(facing)))


def counter(x1, z1, x2, z2, y, facing, material="wood"):
    """A worktop on upside-down stairs, seen from `facing`."""
    d.box(x1, y, z1, x2, y, z2, stairs(material, facing, top=True))


def table(x, y, z, top="wood_pressure_plate"):
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, top)


def tiles(x1, z1, x2, z2, y, one, two):
    d.box(x1, y, z1, x2, y, z2, lambda x, _, z: one if (x + z) % 2 else two)


def doors(x, z, floor, facing, wide=1, open=False):
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    d.clear(x, floor + 1, z, x + dx * (wide - 1), floor + 2, z + dz * (wide - 1))
    for i in range(wide):
        left = (i == 0) == (facing in ("north", "east"))
        d.door(x + dx * i, floor + 1, z + dz * i, facing, "wood", "left" if left or wide == 1 else "right", open)


def lining(x1, z1, x2, z2, floor, height, upper, lower=None):
    """Plaster and a dado inside a room's walls, wherever there is no window or door behind."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            behind = [(x + dx, z + dz) for dx, dz in SIDES.values() if not (x1 <= x + dx <= x2 and z1 <= z + dz <= z2)]
            for y in range(floor + 1, floor + height + 1):
                for bx, bz in behind:
                    block = d.get(bx, y, bz)
                    if block and split(block)[0] in ("wall", "accent", "trim", "foundation"):
                        d.set(x, y, z, lower if lower and y == floor + 1 else upper)


def lamp_post(x, z, height=6, arm=None):
    d.set(x, 1, z, "foundation")
    d.box(x, 2, z, x, height, z, "trim_wall")
    if arm:
        dx, dz = SIDES[arm]
        d.set(x, height + 1, z, slab("trim"))
        d.set(x + dx, height + 1, z + dz, slab("trim"))
        d.set(x + dx, height, z + dz, LAMP)
    else:
        d.set(x, height + 1, z, LAMP)
        d.set(x, height + 2, z, slab("trim"))


# ------------------------------------------------------------------------------------------------ Tracks

CX, CZ = 41, 41                                                      # The middle of the turntable
PIT = 12.4
S1, S2, S3, S4 = 84, 91, 98, 105                                     # The sidings, from west to east

ground = {}


def track(*path, worn=False):
    """Lays a track along a line of points. Rails win over sleepers, and sleepers over ballast."""
    along = 0.0
    for (x1, z1), (x2, z2) in zip(path, path[1:]):
        length = math.hypot(x2 - x1, z2 - z1)
        ux, uz = (x2 - x1) / length, (z2 - z1) / length
        for x in range(math.floor(min(x1, x2)) - 4, math.ceil(max(x1, x2)) + 5):
            for z in range(math.floor(min(z1, z2)) - 4, math.ceil(max(z1, z2)) + 5):
                s = (x - x1) * ux + (z - z1) * uz
                off = abs((x - x1) * uz - (z - z1) * ux)
                if -0.5 <= s <= length + 0.5 and 0 <= x < 120 and 0 <= z < 120:
                    rank = 3 if abs(off - 1.1) <= 0.45 else 2 if off <= 2.3 and math.floor(along + s + 0.01) % 2 == 0 else 1 if off <= 3 else 0
                    if rank > ground.get((x, z), (0,))[0]:
                        ground[x, z] = (rank, worn)
        along += length


def arc(x, z, radius, start, end, steps=10):
    """Points on a circle, from one angle to another; 0 is east, 90 south."""
    return [(x + radius * math.cos(math.radians(start + (end - start) * i / steps)), z + radius * math.sin(math.radians(start + (end - start) * i / steps))) for i in range(steps + 1)]


track((CX + 12, CZ), (72, CZ), *arc(72, 29, 12, 90, 0)[1:], (S1, 0))
track((72, CZ), *arc(72, 53, 12, 270, 360)[1:], (S1, 119))
track((S2, 0), (S2, 92), (S1, 99))
track((S3, 7), (S3, 85), (S1, 99))
track((S4, 7), (S4, 78), (S1, 99))
track((CX, CZ + 12), (CX, 104))                                       # Into the erecting shop
track((2, 76), (30, 76), worn=True)                                  # A siding nobody uses

# ---- The ground: cobbles where people work, cinders round the tracks, weeds where nobody goes

for x in range(120):
    for z in range(120):
        n = d.random.random()
        grass = z >= 73 and z <= 79 and x < 36 or x > 99 and z > 84 or x < 14 and z < 18 or 62 < x < 80 and z < 34
        d.set(x, 0, z, "grass" if grass else "cobbles" if n < 0.93 else "gravel")
for (x, z), (rank, worn) in ground.items():
    n = d.random.random()
    if worn:
        block = "brown_terracotta" if rank == 3 else "dark_oak_log[axis=z]" if rank == 2 else "grass" if n < 0.6 else "gravel"
    else:
        block = "polished_andesite" if rank == 3 else log("dark_oak_log", "x" if x > 78 or abs(x - CX) < 3 else "z") if rank == 2 else "gravel" if n < 0.97 else "coarse_dirt"
    d.set(x, 0, z, block)
for x in range(120):                                                 # The pavements along the streets
    for z in (118, 119):
        if ground.get((x, z), (0,))[0] < 3:
            d.set(x, 0, z, "paving")
    if x < 80 or x > 95:
        d.set(x, 0, 0, "paving")
d.box(119, 0, 0, 119, 0, 119, "paving")
d.box(0, 0, 0, 0, 0, 119, "paving")

# ------------------------------------------------------------------------------------------------ The roundhouse

RI, RO, FIRST, STALL, COUNT = 19, 37, 123.75, 22.5, 9
LAST = FIRST + STALL * COUNT
CLOSED = {3, 4, 7}                                                                 # Stalls with their doors shut


def polar(x, z):
    """Distance from the middle, the stall, and the place in it: u along its track, v across."""
    r = math.hypot(x - CX, z - CZ)
    angle = math.degrees(math.atan2(z - CZ, x - CX)) % 360
    stall = math.floor((angle - FIRST) / STALL)
    t = math.radians(angle - (FIRST + STALL * (stall + 0.5)))
    return r, angle, stall, r * math.cos(t), r * math.sin(t)


def in_ring(x, z, low=RI, high=RO):
    r, angle, *_ = polar(x, z)
    return low <= r <= high and FIRST <= angle <= LAST


def roof_height(r):
    """In halves of a block."""
    return 2 * 14 if 25.5 <= r <= 30.5 else round(2 * (8.5 + (r - 18) * 0.36)) if r < 25.5 else round(2 * (11.4 - (r - 30.5) * 0.36))


for x in range(1, 80):
    for z in range(1, 80):
        r, angle, stall, u, v = polar(x, z)
        if not FIRST - 2.5 <= angle <= LAST + 2.5 or r > RO + 2:
            continue
        boundary = r * math.sin(math.radians(STALL / 2)) - abs(v)     # How far from the line between two stalls
        if in_ring(x, z):
            around = [polar(x + dx, z + dz) for dx, dz in SIDES.values()]
            outer = any(a[0] > RO for a in around)
            inner = any(a[0] < RI for a in around)
            end = any(not FIRST <= a[1] <= LAST for a in around)
            d.set(x, 0, z, "paving_2" if boundary < 1.2 else "paving")
            top = roof_height(r)
            if outer or end:
                window = outer and abs(v) <= 2.3 or end and not outer and not inner and (22 <= r <= 24.5 or 32 <= r <= 34.5)
                for y in range(1, (top + 1) // 2):
                    d.set(x, y, z, PANE if window and 3 <= y <= 7 and not (y == 7 and outer and abs(v) > 1.5) else "foundation" if y == 1 else "trim" if window and y in (2, 8) else "wall")
            elif inner:
                for y in range(1, (top + 1) // 2):
                    gate = abs(v) <= 2.7
                    if gate and y <= 7:
                        if stall in CLOSED:
                            brace = abs(abs(v) - abs(y - 4) * 0.8) < 0.5 or y in (1, 7)
                            d.set(x, y, z, PANE if y == 6 and abs(v) > 1 else log("wood_beam") if brace else "wood")
                    else:
                        d.set(x, y, z, "trim" if gate and y == 8 else "accent")
            d.set(x, top // 2, z, "roof")
            if top % 2:
                d.set(x, top // 2 + 1, z, slab("roof"))
            if 25.5 <= r <= 30.5:                                   # The raised strip with its windows
                if any(not 25.5 <= a[0] <= 30.5 for a in around) or end:
                    for y in range(10, 14):
                        d.set(x, y, z, "accent" if boundary < 0.8 or end or y == 10 else PANE)
                if boundary < 0.6:
                    d.set(x, 15, z, slab("roof"))
            if boundary < 0.75 and not (outer or inner or end) and top // 2 < 14:   # Rafters between the stalls
                d.set(x, top // 2 - 1, z, "wood")
        elif FIRST <= angle <= LAST and RO < r <= RO + 1.3 and boundary < 1.1:       # Buttresses
            d.box(x, 1, z, x, 7, z, "accent")
            d.set(x, 1, z, "foundation")
            d.set(x, 8, z, slab("trim"))
        elif RO < r <= RO + 1 and FIRST <= angle <= LAST:
            d.set(x, 9, z, slab("roof"))
        elif RI - 1.2 <= r < RI and FIRST <= angle <= LAST:
            d.set(x, 9, z, slab("roof"))
            d.set(x, 8, z, "trim" if boundary < 1 else slab("trim", top=True))
for i in range(COUNT + 1):                                            # Posts, columns and door leaves on the lines between the stalls
    angle = math.radians(FIRST + STALL * i)
    ends = i in (0, COUNT)

    def place(r, side=0):
        return round(CX + r * math.cos(angle) - side * math.sin(angle)), round(CZ + r * math.sin(angle) + side * math.cos(angle))
    if not ends:
        for r in (25.5, 30.5):
            x, z = place(r)
            d.box(x, 1, z, x, 12, z, "wood_beam")
            d.set(x, 1, z, "foundation")
        if not (i - 1 in CLOSED and i in CLOSED):                    # Leaves folded back against each other
            for r in (15.6, 16.4, 17.2, 18):
                x, z = place(r)
                d.box(x, 1, z, x, 7, z, lambda x, y, z: log("wood_beam") if y in (1, 4, 7) else "wood")
for i in range(COUNT):                                                # A stack for each stall
    angle = math.radians(FIRST + STALL * (i + 0.5))
    x, z = round(CX + 22 * math.cos(angle)), round(CZ + 22 * math.sin(angle))
    d.box(x - 1, 9, z - 1, x + 1, 9, z + 1, IRON)
    d.set(x, 9, z, "air")
    for side, (dx, dz) in SIDES.items():
        d.set(x + dx, 8, z + dz, stairs(IRON, side, top=True))
    d.box(x, 10, z, x, 14, z, "trim_wall")
    d.set(x, 15, z, "trim")
    d.set(x, 16, z, slab("trim"))
    for dx, dz in SIDES.values():
        d.set(x + dx, 11, z + dz, slab("trim"))

# Tracks in the stalls, with pits between the rails
for x in range(1, 80):
    for z in range(1, 80):
        r, angle, stall, u, v = polar(x, z)
        if FIRST <= angle <= LAST and 12.5 <= r <= 34:
            off = abs(v)
            if abs(off - 1.1) <= 0.45:
                d.set(x, 0, z, "polished_andesite")
            elif off <= 2.3 and r < RI:
                d.set(x, 0, z, "gravel" if math.floor(u) % 2 else log("dark_oak_log", "z" if 157 < angle < 203 else "x"))
            elif r < RI and off <= 3.2:
                d.set(x, 0, z, "gravel")
            if off < 0.6 and 23 <= u <= 32 and stall in (1, 2, 5, 6):
                d.set(x, 0, z, "air")
                d.set(x, -1, z, "air" if u <= 30 else "trim")
                d.set(x, -2, z, "paving")
                if u > 30.8:
                    d.set(x, 0, z, "trim")
                    d.set(x, -1, z, "trim")

# ---- The turntable

for x in range(CX - 14, CX + 15):
    for z in range(CZ - 14, CZ + 15):
        r = math.hypot(x - CX, z - CZ)
        if r <= PIT:
            d.set(x, 0, z, "air")
            d.set(x, -1, z, "air")
            d.set(x, -2, z, "polished_andesite" if 9.6 < r <= 10.6 else "gravel" if d.random.random() < 0.85 else "coarse_dirt")
        elif r <= PIT + 1.1:
            d.set(x, 0, z, "trim")
            d.set(x, -1, z, "foundation")
for x in range(CX - 12, CX + 13):                                     # The bridge
    d.box(x, 0, CZ - 2, x, 0, CZ + 2, "wood")
    for z in (CZ - 1, CZ + 1):
        d.set(x, 0, z, "polished_andesite")
        d.set(x, -1, z, "trim")
    for z, side in ((CZ - 3, "south"), (CZ + 3, "north")):
        d.set(x, 0, z, slab("wood", top=True))
        if abs(x - CX) in (4, 8, 12, 0):
            d.set(x, -1, z, stairs("wood", side, top=True))
        d.set(x, 1, z, "iron_bars") if abs(x - CX) < 12 else None
for z in (CZ - 2, CZ, CZ + 2):
    for x in (CX - 10, CX + 10):
        d.set(x, -1, z, "polished_basalt[axis=x]")
d.clear(CX + 11, 1, CZ + 3, CX + 11, 1, CZ + 3)
d.set(CX - 11, 1, CZ - 3, "lever[face=floor,facing=east]")
for i, z in enumerate((CZ + 10, CZ + 11)):                            # Steps out of the pit
    d.box(CX + 5, -1 + i, z, CX + 6, -1 + i, z, stairs("trim", "south"))
d.box(CX + 5, -1, CZ + 11, CX + 6, -1, CZ + 11, "foundation")

# ------------------------------------------------------------------------------------------------ Engines

def wheel(p, u, v, stair="red_nether_brick", full="red_nether_bricks"):
    """A driving wheel three blocks across, its middle at u."""
    for du in (-1, 0, 1):
        for h in (1, 2, 3):
            corner = du and h != 2
            p.set(u + du, h, v, stairs(stair, "east" if du < 0 else "west", top=h == 1) if corner else BASALT if du == 0 and h == 2 else full)


def buffers(p, u, facing, h=2):
    for v in (-2, 2):
        p.set(u, h, v, f"lightning_rod[facing={facing}]")


def giant(p):
    """The heavy freight engine with its tender, 23 long. Its boiler is five blocks thick."""
    p.box(0, 2, -2, 0, 3, 2, "red_concrete")
    p.box(0, 1, -2, 0, 1, 2, stairs(IRON, "east"))
    buffers(p, -1, "west")
    p.box(1, 2, -1, 14, 3, 1, IRON)
    p.box(1, 1, 0, 14, 1, 0, BLACK)
    for u in (4, 7, 10, 13):
        for v in (-1, 1):
            wheel(p, u, v)
    p.both(1, 1, 1, 2, 1, BASALT)
    p.both(1, 2, 2, 3, 3, IRON)
    p.both(3, 2, 2, 12, 2, "lightning_rod[facing=east]")
    p.both(4, 4, 2, 11, 4, f"{IRON}_slab[type=bottom]")
    for u in range(0, 12):
        block = IRON if u < 3 else "gold_block" if u in (3, 7, 11) else STEEL
        stair = IRON if u < 3 else "waxed_cut_copper" if u in (3, 7, 11) else STEEL
        p.box(u, 4, -1, u, 8, 1, block if block != "gold_block" else "waxed_cut_copper")
        p.both(u, 5, 2, u, 7, block if block != "gold_block" else "waxed_cut_copper")
        p.both(u, 8, 2, u, 8, stairs(stair, "south"))
    p.set(-1, 6, 0, "waxed_copper_trapdoor[facing=west,half=bottom,open=true]")
    p.set(-1, 5, 0, "polished_blackstone_button[face=wall,facing=west]")
    p.box(0, 9, 0, 0, 9, 0, LAMP)
    p.set(1, 9, 0, "polished_basalt[axis=y]")
    p.set(1, 10, 0, "hopper[facing=down]")
    p.set(5, 9, 0, "waxed_copper_block")
    p.set(5, 10, 0, "waxed_cut_copper_slab[type=bottom]")
    p.box(8, 9, 0, 9, 9, 0, STEEL)
    p.set(10, 9, 0, "bell[attachment=floor,facing=west]")
    p.box(12, 3, -2, 15, 3, 2, STEEL)                                 # Cab
    p.both(12, 2, 2, 15, 2, IRON)
    p.box(12, 4, -2, 12, 8, 2, STEEL)
    p.both(12, 7, 1, 12, 7, "glass")
    p.both(13, 4, 2, 13, 8, STEEL)
    p.set(13, 6, -2, PANE)
    p.set(13, 6, 2, PANE)
    p.both(14, 7, 2, 14, 8, STEEL)
    p.box(11, 9, -1, 15, 9, 1, STEEL)
    p.both(11, 9, 2, 15, 9, f"{STEEL}_slab[type=bottom]")
    p.set(12, 4, 0, "blast_furnace[facing=east]")
    for v in (-1, 0, 1):
        p.set(13, 5, v, "lever[face=wall,facing=east]" if v else "tripwire_hook[facing=east]")
    p.set(13, 4, 1, stairs("wood", "south"))
    p.box(16, 2, -2, 22, 2, 2, IRON)                                  # Tender
    p.box(16, 3, -2, 22, 5, 2, STEEL)
    p.both(16, 6, 2, 22, 6, "waxed_cut_copper")
    p.box(17, 5, -1, 20, 6, 1, lambda u, h, v: "coal_block" if (u * 3 + v) % 4 else BLACK)
    p.box(18, 7, 0, 19, 7, 0, "coal_block")
    p.box(16, 4, -1, 16, 6, 1, "air")
    p.box(21, 6, -1, 22, 6, 1, STEEL)
    p.set(22, 7, 0, "iron_trapdoor[facing=west,half=bottom,open=false]")
    for u in (17, 18, 20, 21):
        p.both(u, 1, 1, u, 1, BASALT)
    buffers(p, 23, "east")


def tank_engine(p, body, stair, wheels=("polished_deepslate", "polished_deepslate"), open_front=False, tanks=True):
    """A small engine that carries its own water, 12 long."""
    p.box(0, 2, -2, 0, 2, 2, "red_concrete")
    buffers(p, -1, "west")
    p.box(1, 2, -1, 11, 3, 1, IRON)
    for u in (3, 6, 9):
        for v in (-1, 1):
            wheel(p, u, v, *wheels)
    p.both(3, 2, 2, 8, 2, "lightning_rod[facing=east]")
    p.both(1, 2, 2, 2, 2, IRON)
    p.both(1, 4, 2, 7, 4, f"{IRON}_slab[type=bottom]")
    for u in range(1, 8):
        block = IRON if u < 3 else body
        p.box(u, 4, -1, u, 5, 1, block)
        p.set(u, 6, 0, block)
        p.both(u, 6, 1, u, 6, stairs(IRON if u < 3 else stair, "south"))
    if open_front:                                                   # The tubes, for once in daylight
        p.box(1, 4, -1, 1, 6, 1, "waxed_copper_grate")
    else:
        p.set(0, 5, 0, "waxed_copper_trapdoor[facing=west,half=bottom,open=true]")
    if tanks:
        p.both(4, 4, 2, 7, 5, body)
        p.both(4, 6, 2, 7, 6, stair + "_slab[type=bottom]")
    p.set(2, 7, 0, "polished_basalt[axis=y]")
    p.set(2, 8, 0, "hopper[facing=down]")
    p.set(5, 7, 0, "waxed_copper_block")
    p.box(8, 3, -2, 11, 3, 2, IRON)
    p.box(8, 4, -2, 8, 6, 2, body)
    p.both(8, 6, 1, 8, 6, "glass")
    p.box(11, 4, -2, 11, 6, 2, body)
    p.box(11, 6, -1, 11, 6, 1, PANE)
    p.both(9, 4, 2, 9, 4, body)
    p.box(7, 7, -1, 12, 7, 1, body)
    p.both(7, 7, 2, 12, 7, stair + "_slab[type=bottom]")
    p.set(8, 4, 0, "blast_furnace[facing=east]")
    p.set(9, 5, 0, "lever[face=wall,facing=east]")
    p.set(10, 4, 1, stairs("wood", "south"))
    p.set(9, 1, 3, stairs("wood", "east"))                           # Steps for the driver
    p.box(10, 1, 3, 10, 2, 3, "wood")
    buffers(p, 12, "east")


def diesel(p):
    """A shunter in orange and white, 15 long: engine hood in front, cab behind."""
    orange, white = "orange_concrete", WHITE
    p.box(0, 2, -2, 14, 2, 2, IRON)
    for u in (2, 4, 10, 12):
        p.both(u, 1, 1, u, 1, BASALT)
    p.both(1, 1, 2, 5, 1, f"{IRON}_slab[type=top]")
    p.both(9, 1, 2, 13, 1, f"{IRON}_slab[type=top]")
    p.box(7, 1, -1, 7, 1, 1, DARK)
    p.box(1, 3, -1, 8, 4, 1, orange)
    p.box(1, 5, -1, 8, 5, 1, white)
    p.box(1, 3, -1, 1, 4, 1, lambda u, h, v: BLACK if (h + v) % 2 else "yellow_concrete")
    p.both(3, 4, 1, 7, 4, "waxed_oxidized_copper_grate")
    p.box(3, 6, 0, 4, 6, 0, "iron_block")
    p.set(6, 6, 0, "polished_basalt[axis=y]")
    p.set(2, 6, 0, LAMP)
    p.both(0, 3, 2, 8, 3, "iron_bars")
    p.box(0, 3, -1, 0, 3, -1, "iron_bars")
    p.box(0, 3, 1, 0, 3, 1, "iron_bars")
    p.box(9, 3, -2, 13, 6, 2, orange)
    p.box(10, 3, -1, 12, 6, 1, "air")
    p.box(9, 5, -2, 13, 5, 2, "glass")
    p.both(9, 5, 2, 9, 5, white)
    p.both(13, 5, 2, 13, 5, white)
    p.box(9, 7, -2, 13, 7, 2, "smooth_quartz_slab[type=bottom]")
    p.box(12, 3, -2, 12, 4, -2, "air")
    p.box(12, 3, 2, 12, 4, 2, "air")
    p.box(10, 5, -1, 12, 5, 1, "air")
    p.both(12, 1, 3, 12, 1, stairs("wood", "south"))
    p.set(10, 3, 0, stairs("polished_andesite", "west", top=True))
    p.set(10, 4, 0, "lever[face=floor,facing=west]")
    p.set(11, 3, 0, stairs(IRON, "east"))
    p.box(14, 3, -1, 14, 3, 1, "iron_bars")
    buffers(p, -1, "west")
    buffers(p, 15, "east")


def snow_plough(p):
    """A wheel of blades in a steel mouth, for the passes in winter. 14 long."""
    wood = "red_terracotta"
    chassis(p, 3, 13)
    for v in range(-3, 4):                                           # The mouth
        for h in range(1, 8):
            far = math.hypot(v, h - 4)
            if far <= 3.6:
                blade = v == 0 or h == 4 or abs(v) == abs(h - 4)
                p.set(1, h, v, "gold_block" if far < 0.5 else "iron_block" if blade else BLACK)
                p.set(2, h, v, IRON)
            if max(abs(v), abs(h - 4)) == 3:
                p.set(0, h, v, "iron_block" if far > 3.6 or h in (1, 7) else "light_gray_concrete")
                p.set(1, h, v, "iron_block")
    p.box(3, 3, -2, 13, 5, 2, wood)
    p.box(4, 3, -1, 12, 5, 1, "air")
    for u in (4, 7, 11):
        p.both(u, 4, 2, u, 4, PANE)
    p.box(3, 6, -1, 13, 6, 1, "polished_andesite")
    p.both(3, 6, 2, 13, 6, "polished_andesite_slab[type=bottom]")
    p.box(4, 7, -1, 6, 8, 1, wood)                                    # A lookout above
    p.box(4, 8, -1, 4, 8, 1, "glass")
    p.box(4, 9, -1, 6, 9, 1, "polished_andesite_slab[type=bottom]")
    p.set(10, 7, 0, "polished_basalt[axis=y]")
    p.set(10, 8, 0, "hopper[facing=down]")
    p.box(9, 3, -2, 9, 4, -2, "air")
    p.box(9, 3, 2, 9, 4, 2, "air")
    p.both(9, 1, 3, 9, 1, stairs("wood", "south"))
    p.box(4, 3, -1, 6, 4, 1, IRON)                                    # The engine behind the wheel
    p.set(7, 3, 0, "blast_furnace[facing=east]")
    p.set(7, 4, 0, "blast_furnace[facing=east]")
    p.set(12, 3, 1, "barrel[facing=up]")
    p.set(12, 3, -1, "coal_block")
    p.box(4, 6, 0, 4, 6, 0, "polished_andesite")


# ------------------------------------------------------------------------------------------------ Wagons

def chassis(p, first, last, deck="wood", beam=IRON):
    p.box(first, 2, -2, last, 2, 2, beam)
    p.box(first, 2, -1, last, 2, 1, deck)
    for u in (first + 1, first + 2, last - 2, last - 1):
        p.both(u, 1, 1, u, 1, BASALT)
    p.box(first + 4, 1, 0, last - 4, 1, 0, beam)
    p.set(first - 1, 2, 0, "iron_chain[axis=x]")
    p.set(last + 1, 2, 0, "iron_chain[axis=x]")


def van(p, n, side, frame, roof="roof", opens=(1,), cargo=None):
    """A covered goods wagon with a sliding door in the middle; `opens` tells on which sides (1, -1) it stands open."""
    chassis(p, 0, n - 1)
    m = n // 2
    for u in range(n):
        post = u % 4 == 0 or u == n - 1 or u in (m - 2, m + 2)
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, frame if post else side)
        if u in (0, n - 1):
            p.box(u, 3, -1, u, 5, 1, side)
        p.box(u, 6, -1, u, 6, 1, roof)
        p.both(u, 6, 2, u, 6, stairs(roof, "south") if roof in ("roof", "wood") else roof)
    for v in (-2, 2):
        if v // 2 in opens:
            p.box(m - 1, 3, v, m + 1, 5, v, "air")
            p.box(m + 2, 3, v + v // 2, m + 4, 5, v + v // 2, frame)  # The door, slid aside
            p.box(m - 1, 1, v + v // 2, m, 1, v + v // 2, stairs("wood", "north" if v > 0 else "south")) if cargo != "dock" else None
        else:
            p.box(m - 1, 3, v, m + 1, 5, v, frame)


def tank(p, n, shell, stair, band):
    chassis(p, 0, n - 1)
    for u in range(1, n - 1):
        block = band if u in (1, n // 2, n - 2) else shell
        p.box(u, 3, -1, u, 6, 1, block)
        p.both(u, 4, 2, u, 5, block)
        if stair:
            p.both(u, 6, 2, u, 6, stairs(stair, "south"))
            p.both(u, 3, 2, u, 3, stairs(stair, "south", top=True))
    p.box(n // 2, 7, 0, n // 2, 7, 0, band)
    p.set(n // 2, 8, 0, "iron_trapdoor[facing=west,half=bottom,open=false]")
    p.set(n // 2 - 1, 7, 0, "iron_bars")
    p.set(n // 2 + 1, 7, 0, "iron_bars")
    p.box(n - 1, 3, 0, n - 1, 6, 0, "ladder[facing=east]")


def hopper(p, n, side, load):
    chassis(p, 0, n - 1)
    for u in range(1, n - 1):
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, "iron_block" if u % 3 == 1 else side)
    p.box(1, 3, -1, n - 2, 4, 1, load)
    for u in (1, n - 2):
        p.box(u, 3, -1, u, 5, 1, side)
    for u in range(2, n - 2):
        for v in (-1, 0, 1):
            if (u * 5 + v * 3) % 4 and abs(u - n / 2) < 3.6:
                p.set(u, 5, v, load)
    p.box(4, 6, 0, n - 5, 6, 0, load)
    p.both(1, 6, 2, n - 2, 6, f"{IRON}_slab[type=bottom]")


def container(x, y, z, colour, turns=0, open=False, along=7):
    """A steel box, `along` long, 3 wide and 3 high, ribbed."""
    p = Pen(x, y, z, turns)
    for u in range(along):
        for v in (-1, 0, 1):
            for h in range(3):
                skin = u in (0, along - 1) or abs(v) == 1 or h in (0, 2)
                if skin and not (open and u == along - 1 and v == 0 and h < 2) and not (open and 0 < u and v == 0 and h == 0):
                    p.set(u, h, v, colour + ("_terracotta" if u % 2 and abs(v) == 1 and h == 1 else "_concrete"))
    if open:
        p.box(1, 0, 0, along - 1, 1, 0, "air")


def flat(p, n):
    chassis(p, 0, n - 1)
    p.both(0, 2, 2, n - 1, 2, "wood")


def logs(p, n):
    flat(p, n)
    for u in (1, n // 2, n - 2):
        p.both(u, 3, 2, u, 5, "iron_bars[east=false,north=false,south=false,west=false]")
    for v, h in ((-1, 3), (0, 3), (1, 3), (-1, 4), (0, 4), (1, 4), (0, 5)):
        p.box((v + h) % 2, h, v, n - 1 - (v * h) % 2, h, v, "wood_log[axis=x]" if (v + h) % 3 else "wood_beam[axis=x]")


def cattle(p, n):
    chassis(p, 0, n - 1)
    for u in range(n):
        post = u % 3 == 0 or u == n - 1
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, "wood_beam" if post else "wood_fence")
            p.set(u, 4, v, "wood_beam[axis=x]")
        if u in (0, n - 1):
            p.box(u, 3, -1, u, 5, 1, "wood_fence")
            p.box(u, 4, -1, u, 4, 1, "wood_beam[axis=z]")
        p.box(u, 6, -2, u, 6, 2, slab("wood"))
    m = n // 2
    p.box(m, 3, 2, m + 1, 5, 2, "air")
    p.box(m, 1, 3, m + 1, 1, 3, stairs("wood", "north"))
    p.box(1, 2, -1, n - 2, 2, 1, "hay_block[axis=y]")
    p.set(1, 3, -1, "hay_block[axis=x]")
    p.set(2, 3, -1, "hay_block[axis=z]")
    p.set(n - 2, 3, 1, "cauldron")
    p.set(n - 2, 3, -1, "bell[attachment=floor,facing=west]")


def cage(p, n):
    """A circus wagon: bars, gold scrolls, straw, and nobody home. One gate stands open."""
    chassis(p, 0, n - 1, "hay_block[axis=y]", "red_concrete")
    p.both(0, 2, 2, n - 1, 2, "red_concrete")
    for u in range(n):
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, "gold_block" if u in (0, n - 1) else "red_concrete" if u == n // 2 else "iron_bars")
            p.set(u, 6, v, "yellow_concrete" if u % 2 else "red_concrete")
        p.box(u, 6, -1, u, 6, 1, "red_concrete" if u % 2 else "yellow_concrete")
        p.set(u, 7, 0, "red_wool" if u % 2 else "yellow_wool")
        if u in (0, n - 1, n // 2):
            p.box(u, 3, -1, u, 5, 1, "red_concrete")
    p.box(2, 3, 2, 3, 4, 2, "air")
    p.box(2, 1, 3, 3, 1, 3, stairs("wood", "north"))
    p.set(1, 3, -1, "water_cauldron[level=1]")
    p.set(3, 3, -1, "bone_block[axis=x]")
    p.set(n - 3, 3, 0, "yellow_carpet")
    p.set(n - 2, 3, -1, "hay_block[axis=x]")


def show_wagon(p, n):
    """The circus people's own van, striped like the tent, with the ringmaster's things in it."""
    chassis(p, 0, n - 1, "purple_wool", "gold_block")
    p.both(0, 2, 2, n - 1, 2, "yellow_concrete")
    for u in range(n):
        colour = "light_blue_concrete" if u % 2 else WHITE
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, colour)
            if u in (2, 3, n - 3, n - 4):
                p.set(u, 4, v, "yellow_stained_glass_pane")
        if u in (0, n - 1):
            p.box(u, 3, -1, u, 5, 1, colour)
        p.both(u, 6, 2, u, 6, "yellow_concrete")
        p.box(u, 6, -1, u, 6, 1, "light_blue_concrete" if u % 2 else WHITE)
        p.set(u, 7, 0, "light_blue_wool" if u % 2 else "white_wool")
    m = n // 2
    p.box(m, 3, 2, m, 4, 2, "air")
    p.set(m, 1, 3, stairs("wood", "north"))
    p.set(1, 3, -1, "magenta_bed[facing=west,part=head]")
    p.set(2, 3, -1, "magenta_bed[facing=west,part=foot]")
    p.set(1, 3, 1, "loot:treasure[facing=east]")
    p.set(m, 3, -1, "jukebox")
    p.set(m, 4, -1, "creeper_head[rotation=0]")
    p.set(m + 1, 3, -1, "note_block")
    p.set(n - 2, 3, -1, "red_shulker_box")
    p.set(n - 2, 4, -1, "yellow_shulker_box")
    p.set(n - 2, 3, 0, "target")
    p.set(n - 2, 3, 1, "tnt")
    p.set(m, 5, 0, LAMP)


def brake_van(p, n=10):
    """The guard's van: a room with a stove, a lookout on top, a balcony at each end."""
    chassis(p, 0, n - 1)
    red = "red_terracotta"
    for u in range(2, n - 2):
        for v in (-2, 2):
            p.box(u, 3, v, u, 5, v, red)
            if u in (3, n - 4):
                p.set(u, 4, v, PANE)
    for u in (2, n - 3):
        p.box(u, 3, -1, u, 5, 1, red)
        p.box(u, 3, 0, u, 4, 0, "air")
    for u in range(n):
        p.box(u, 6, -1, u, 6, 1, "roof")
        p.both(u, 6, 2, u, 6, stairs("roof", "south"))
    for u in (0, n - 1):
        p.both(u, 3, 2, u, 5, POST)
        p.box(u, 3, -1, u, 3, 1, "iron_bars")
    p.both(1, 1, 3, 1, 1, stairs("wood", "south"))
    p.box(4, 6, -1, 5, 6, 1, "air")
    p.box(3, 7, -1, 6, 7, 1, "glass")
    p.box(4, 7, 0, 5, 7, 0, "air")
    p.box(3, 8, -1, 6, 8, 1, slab("roof"))
    p.set(3, 3, -1, "furnace[facing=south]")
    p.box(3, 4, -1, 3, 9, -1, "iron_bars[east=false,north=false,south=false,west=false]")
    p.set(4, 3, 1, "orange_bed[facing=east,part=foot]")
    p.set(5, 3, 1, "orange_bed[facing=east,part=head]")
    p.set(6, 3, -1, "loot:home[facing=south]")
    p.set(5, 3, -1, stairs("wood", "north"))
    p.set(6, 3, 1, "barrel[facing=up]")
    p.set(6, 4, 1, "white_candle[candles=2,lit=false]")


def crane_wagon(p):
    """The breakdown crane, its jib laid over the flat wagon in front."""
    chassis(p, 10, 20)
    yellow = "yellow_concrete"
    p.box(13, 3, -1, 17, 3, 1, IRON)
    p.box(13, 4, -2, 18, 6, 2, yellow)
    p.box(14, 4, -1, 17, 6, 1, "air")
    p.box(13, 5, -1, 13, 6, 1, "glass")
    p.both(14, 5, 2, 15, 6, "glass")
    p.box(18, 4, -2, 19, 5, 2, BLACK)
    p.box(16, 4, 2, 16, 5, 2, "air")
    p.box(13, 7, -2, 18, 7, 2, "iron_block")
    p.box(16, 1, 3, 16, 1, 3, stairs("wood", "north"))
    p.set(16, 3, 2, "wood_slab[type=top]")
    p.set(14, 4, 0, "lever[face=floor,facing=west]")
    p.set(15, 4, 0, stairs(IRON, "east"))
    p.box(17, 8, 0, 17, 9, 0, "polished_basalt[axis=y]")
    for i in range(13):                                               # The jib
        h = 6 + round(i * 0.42)
        for v in (-1, 1):
            p.set(12 - i, h, v, yellow if i % 3 else BLACK)
        if i % 3 == 0:
            p.set(12 - i, h, 0, yellow)
    p.box(13, 8, 0, 13, 10, 0, "iron_bars")
    p.box(0, 11, 0, 1, 11, 0, yellow)
    p.box(0, 6, 0, 0, 10, 0, "iron_chain[axis=y]")
    p.set(0, 5, 0, "iron_block")
    flat(p, 9)                                                       # Its match wagon with sleepers and rail
    p.box(2, 3, -1, 3, 3, 1, "wood_log[axis=z]")
    p.box(6, 3, -1, 7, 4, 1, "wood_log[axis=z]")


def car(p, colour):
    """A small motor car on a flat wagon, sideways to nothing: nose west, four long."""
    p.box(0, 0, -1, 3, 0, 1, colour + "_concrete")
    p.both(0, 0, 1, 0, 0, IRON)
    p.both(3, 0, 1, 3, 0, IRON)
    p.box(1, 1, -1, 2, 1, 1, "black_stained_glass")
    p.box(1, 2, -1, 2, 2, 1, "smooth_stone_slab[type=bottom]")
    p.box(0, 1, -1, 0, 1, 1, colour + "_carpet")
    p.box(3, 1, -1, 3, 1, 1, colour + "_carpet")


# ------------------------------------------------------------------------------------------------ In and around the roundhouse

giant(Pen(CX - 11, 0, CZ))                                           # On the turntable, about to go somewhere
d.clear(CX + 3, 1, CZ + 3, CX + 5, 1, CZ + 3)
d.set(CX + 4, 1, CZ + 3, stairs("wood", "west"))
d.box(CX + 3, 1, CZ + 3, CX + 3, 2, CZ + 3, "wood")
tank_engine(Pen(11, 0, CZ), "mangrove_planks", "mangrove")            # West stall, over its pit
tank_engine(Pen(CX, 0, 11, 1), "warped_planks", "warped", open_front=True)   # North stall, its smokebox door off
d.set(39, 1, 8, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
d.set(40, 1, 7, "barrel[facing=up]")
d.set(42, 1, 7, "wood_fence")
d.box(43, 1, 6, 44, 1, 6, "lightning_rod[facing=east]")


def spot(stall, u, v=0.0):
    """The block at a place in a stall."""
    t = math.radians(FIRST + STALL * (stall + 0.5))
    return round(CX + u * math.cos(t) - v * math.sin(t)), round(CZ + u * math.sin(t) + v * math.cos(t))


# Under the tarpaulin in the north-west stall stands the engine that pulled the opening train
for x in range(1, 41):
    for z in range(1, 41):
        r, angle, stall, u, v = polar(x, z)
        if stall != 4 or not 20.3 <= u <= 33.4 or abs(v) > 2.75:
            continue
        height = 7 if u < 24 else 8 if 30 < u < 31.6 and abs(v) < 0.8 else 5 if abs(v) < 1.7 else 4
        height -= abs(v) > 2.2
        for y in range(1, height + 1):
            shell = y > 5 and height == 8 or y >= height - (1 if abs(v) > 1.6 or u < 21.6 or 23 < u < 24.6 else 0) or abs(v) > 1.9 or u < 21.4 or u > 32.3
            if y > 6 and u < 21.4 or y == height and abs(v) > 2.2 and u < 24.6 and y > 5:
                continue
            if shell and not (u > 32 and abs(v) < 0.75 and y < 3):
                d.set(x, y, z, "brown_wool" if (x + z + y) % 7 else "gray_wool")
            elif not shell and 25 <= u <= 31 and abs(v) < 0.5 and y in (3, 4):
                d.set(x, y, z, "waxed_cut_copper" if y == 3 else "waxed_copper_bulb")
x, z = spot(4, 23)
d.set(x, 1, z, "loot:treasure[facing=west]")
d.set(x + 1, 1, z, "bell[attachment=floor,facing=west]")

for i, u in enumerate((21.5, 26, 30.5)):                              # Wheels waiting for their engine
    x, z = spot(3, u)
    p = Pen(x, 0, z)
    for v in (-1, 1):
        wheel(p, 0, v, "polished_deepslate" if i == 1 else "red_nether_brick", STEEL if i == 1 else "red_nether_bricks")
    p.box(0, 2, 0, 0, 2, 0, BASALT)
x, z = spot(3, 34)
d.set(x, 1, z, "barrel[facing=up]")

# The fitters' bay
x, z = spot(5, 34.5)
counter(x - 2, z, x + 3, z, 1, "south")
for dx, what in ((-2, "grindstone[face=floor,facing=south]"), (0, "smooth_stone_slab[type=bottom]"), (1, "lever[face=floor,facing=north]"), (3, "red_candle[candles=1,lit=false]")):
    d.set(x + dx, 2, z, what)
x, z = spot(5, 21, 2.6)
d.set(x, 1, z, "anvil[facing=north]")
d.loot(*spot(5, 24, -3.0)[:1], 1, spot(5, 24, -3.0)[1], "tools", "east")
x, z = spot(5, 27, 3)
d.box(x, 1, z, x, 2, z, "barrel[facing=up]")
d.set(x + 1, 1, z, "cauldron")

# Stall seven: the night shift moved in and never moved out
for u, v, facing, colour in ((25, -2.4, "north", "red"), (28.5, -2.6, "north", "gray"), (32.5, -2.6, "east", "blue"), (33, 2.4, "east", "white"), (25.5, 2.6, "north", "brown")):
    x, z = spot(7, u, v)
    d.bed(x, 1, z, facing, colour)
x, z = spot(7, 29, 0.8)
d.set(x, 1, z, "campfire[lit=false,facing=north]")
for dx, dz, facing in ((-1, 1, "north"), (1, 1, "west"), (1, -1, "south"), (-2, 0, "east")):
    d.set(x + dx, 1, z + dz, log("wood_log", "x" if dz else "z"))
d.box(*[c for c in (spot(7, 22.5, 2.4)[0], 1, spot(7, 22.5, 2.4)[1])], *[c for c in (spot(7, 22.5, 2.4)[0], 3, spot(7, 22.5, 2.4)[1])], "orange_wool")
x, z = spot(7, 34.8, 0.2)
d.set(x, 1, z, "barrel[facing=up]")
d.set(x, 2, z, "white_candle[candles=3,lit=false]")
x, z = spot(7, 23, -2.8)
d.loot(x, 1, z, "home", "south")

# Stall eight: sand for the rails, and the fire buckets
for x in range(52, 74):
    for z in range(8, 34):
        r, angle, stall, u, v = polar(x, z)
        if stall == 8 and in_ring(x, z, RI + 1.5, RO - 1.5):
            heap = 3 - math.hypot(u - 31, v) * 0.75
            for y in range(1, 1 + max(0, round(heap))):
                d.set(x, y, z, "sand")
for v in (-3, 3):
    x, z = spot(8, 26, v)
    d.set(x, 1, z, "water_cauldron[level=3]")
x, z = spot(8, 23.5)
d.box(x, 1, z, x, 5, z, "wood_fence")                                 # A hand crane
d.box(x, 5, z, x + 3, 5, z, "wood_beam[axis=x]")
d.box(x + 3, 3, z, x + 3, 4, z, "iron_chain[axis=y]")
d.set(x + 3, 2, z, "waxed_copper_grate")

# Stall nought: the lamp room, and the board where every driver hung his number
for i, v in enumerate((-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)):
    x, z = spot(0, 34.6, v)
    d.set(x, 1, z, "barrel[facing=up]" if i % 2 else "wood")
    d.set(x, 2, z, LAMP if i % 2 else "iron_bars")
x, z = spot(0, 28, 3.2)
for i in range(3):
    d.box(x + i, 1, z + i, x + i, 1, z + i, "barrel[facing=up]")
x, z = spot(0, 25, -2.6)
table(x, 1, z)
d.set(x - 1, 1, z, stairs("wood", "west"))
d.loot(*[spot(0, 31, -3)[0], 1, spot(0, 31, -3)[1]], "warehouse", "north")

# The ash pit and the water crane on the track to the shops
d.box(CX, 0, 60, CX, -1, 68, "air")
d.box(CX, -2, 60, CX, -2, 68, "blackstone")
d.set(CX, -1, 68, stairs("trim", "south"))
d.set(CX, 0, 69, stairs("trim", "south"))
d.set(CX, -1, 69, "trim")
d.box(CX, -1, 62, CX, -1, 63, "gray_carpet")
for z in (61, 65):
    d.set(CX + 3, 1, z, "wood_fence")
d.box(CX + 4, 1, 66, CX + 4, 5, 66, "polished_basalt[axis=y]")
d.set(CX + 4, 1, 66, "foundation")
d.box(CX + 1, 6, 66, CX + 4, 6, 66, "polished_basalt[axis=x]")
d.set(CX + 1, 5, 66, "iron_chain[axis=y]")
d.set(CX + 5, 5, 66, "iron_trapdoor[facing=east,half=bottom,open=true]")
d.box(CX + 3, 1, 68, CX + 4, 1, 70, BLACK)                            # Cinders, and the shovel
d.set(CX + 3, 2, 69, "black_carpet")

# ------------------------------------------------------------------------------------------------ The water tower

WX, WZ = 57, 70
for i in range(8):
    a = math.radians(45 * i + 22.5)
    x, z = round(WX + 4.4 * math.cos(a)), round(WZ + 4.4 * math.sin(a))
    d.box(x, 1, z, x, 12, z, "trim_wall" if i % 2 else "accent")
    d.set(x, 1, z, "foundation")
for y in (5, 9):
    d.cylinder(WX, y, WZ, 4.6, y, slab("trim", top=True), inner=3.6)
d.cylinder(WX, 0, WZ, 5.4, 0, "paving")
d.cylinder(WX, 12, WZ, 7.3, 12, "wood")
d.cylinder(WX, 11, WZ, 5.3, 11, "trim", inner=3.2)
d.cylinder(WX, 13, WZ, 7.3, 13, "iron_bars", inner=6.4)
d.cylinder(WX, 13, WZ, 5.3, 20, "wood", inner=4.2)
for i in range(16):
    a = math.radians(22.5 * i)
    x, z = round(WX + 5 * math.cos(a)), round(WZ + 5 * math.sin(a))
    d.box(x, 13, z, x, 20, z, log("wood_beam"))
for y in (14, 19):
    d.cylinder(WX, y, WZ, 5.3, y, "waxed_cut_copper", inner=4.4)
d.cylinder(WX, 13, WZ, 4.3, 15, "wood")
d.cylinder(WX, 16, WZ, 4.3, 17, "water")
d.cylinder(WX, 1, WZ, 1.2, 12, "accent")                              # The riser
d.cylinder(WX, 1, WZ, 1.2, 1, "foundation")
for i, r in enumerate((6.4, 5.4, 4.4, 3.4, 2.4, 1.4)):
    d.cylinder(WX, 21 + i, WZ, r, 21 + i, "roof", inner=r - 1.6)
    d.cylinder(WX, 22 + i, WZ, r, 22 + i, slab("roof"), inner=r - 1)
d.set(WX, 27, WZ, "roof")
d.box(WX, 28, WZ, WX, 29, WZ, "trim_wall")
d.box(WX, 30, WZ, WX, 31, WZ, "lightning_rod[facing=up]")
d.clear(WX - 1, 21, WZ + 5, WX + 1, 21, WZ + 7)                       # A hatch, and a board across the water
d.box(WX, 18, WZ - 4, WX, 18, WZ + 4, "wood")
for y in range(1, 21):                                               # A ladder to the balcony and on to the hatch
    d.set(WX, y, WZ + 6, "ladder[facing=south]")
    if y < 12:
        d.set(WX, y, WZ + 5, "accent")
d.clear(WX, 19, WZ + 5, WX, 20, WZ + 5)
d.loot(WX, 19, WZ - 4, "tools", "south")

# ------------------------------------------------------------------------------------------------ The coaling tower

TX1, TZ1, TX2, TZ2 = 67, 35, 75, 47
for x in (TX1, TX2 - 1):
    for z in (TZ1, TZ2 - 1):
        d.box(x, 0, z, x + 1, 11, z + 1, "accent")
        d.box(x, 1, z, x + 1, 2, z + 1, "foundation")
for z in (TZ1, TZ2 - 1):                                             # Braces between the legs
    for y in (5,):
        d.box(TX1 + 2, y, z, TX2 - 2, y, z + 1, "trim")
    for i in range(3):
        d.set(TX1 + 2 + i, 6 + i, z, "trim_wall")
        d.set(TX2 - 2 - i, 6 + i, z, "trim_wall")
for i, y in enumerate((9, 10, 11)):                                  # The funnel, and the chute over the track
    a = 2 - i
    d.box(TX1 + a, y, TZ1 + a, TX2 - a, y, TZ2 - a, "accent")
    d.box(TX1 + a, y, TZ1 + a, TX2 - a, y, TZ1 + a, stairs("trim", "south", top=True))
    d.box(TX1 + a, y, TZ2 - a, TX2 - a, y, TZ2 - a, stairs("trim", "north", top=True))
    d.box(TX1 + a, y, TZ1 + a + 1, TX1 + a, y, TZ2 - a - 1, stairs("trim", "east", top=True))
    d.box(TX2 - a, y, TZ1 + a + 1, TX2 - a, y, TZ2 - a - 1, stairs("trim", "west", top=True))
d.box(70, 8, 40, 72, 8, 42, "iron_block")
d.set(71, 7, 41, "hopper[facing=down]")
d.box(TX1, 12, TZ1, TX2, 21, TZ2, lambda x, y, z: "accent" if x in (TX1, TX2) or z in (TZ1, TZ2) or y == 12 else "coal_block" if y < 16 else None)
for y in (15, 19):                                                   # Hoops and ribs hold the coal in
    d.walls(TX1 - 1, y, TZ1 - 1, TX2 + 1, y, TZ2 + 1, "trim")
for x in (TX1 - 1, 71, TX2 + 1):
    for z in (TZ1 - 1, TZ2 + 1):
        d.box(x, 12, z, x, 21, z, "trim")
        d.set(x, 11, z, stairs("trim", "south" if z < 41 else "north", top=True))
for z in (38, 41, 44):
    for x in (TX1 - 1, TX2 + 1):
        d.box(x, 12, z, x, 21, z, "trim")
        d.set(x, 11, z, stairs("trim", "east" if x < 71 else "west", top=True))
for x in range(TX1 + 1, TX2):                                        # What is left in the bunker slopes to one side
    for z in range(TZ1 + 1, TZ2):
        for y in range(16, 16 + max(0, (TZ2 - z) // 2 - 1)):
            d.set(x, y, z, "coal_block" if (x + y + z) % 5 else BLACK)
d.box(TX1 - 2, 21, TZ1 - 2, TX2 + 2, 21, TZ2 + 2, lambda x, y, z: None if TX1 < x < TX2 and TZ1 < z < TZ2 else "wood")
for x in range(TX1 - 2, TX2 + 3):
    for z in range(TZ1 - 2, TZ2 + 3):
        if x in (TX1 - 2, TX2 + 2) or z in (TZ1 - 2, TZ2 + 2):
            d.set(x, 22, z, "iron_bars")
        elif x in (TX1, TX2) or z in (TZ1, TZ2):
            if TX1 <= x <= TX2 and TZ1 <= z <= TZ2:
                d.set(x, 22, z, "accent" if (x, z) in ((TX1, TZ1), (TX2, TZ1), (TX1, TZ2), (TX2, TZ2)) else "trim_wall" if z > 40 or z == TZ1 else "trim_wall")
for x in (TX1, TX2):                                                 # The winding house stands across it on posts
    for z in (TZ1, 41, TZ2):
        d.box(x, 22, z, x, 26, z, "accent")
d.clear(TX1, 22, 44, TX1, 22, 45)                                     # A gap in the rim, and rungs down to the coal
for y in range(16, 22):
    d.set(TX1 + 1, y, 45, "ladder[facing=east]")
d.box(TX1, 27, TZ1, TX2, 27, 41, "wood")
d.walls(TX1, 28, TZ1, TX2, 31, 41, lambda x, y, z: PANE if y in (29, 30) and (x + z) % 3 else "wall")
d.box(TX1, 27, TZ1, TX2, 27, TZ1, "trim")
d.box(TX1, 27, 41, TX2, 27, 41, "trim")
d.gable_roof(TX1 - 1, TZ1 - 1, TX2 + 1, 42, 32, ridge="z", gable="wall")
d.box(TX1, 27, 42, TX2, 27, TZ2, slab("wood", top=True))
for x in (TX1, TX2):
    d.box(x, 28, 42, x, 28, TZ2, "iron_bars")
d.box(TX1, 28, TZ2, TX2, 28, TZ2, "iron_bars")
d.box(70, 28, 41, 71, 30, 41, "air")
d.set(71, 28, 37, "polished_basalt[axis=x]")                           # The winch
d.box(69, 28, 37, 73, 29, 38, "polished_basalt[axis=x]")
d.box(69, 28, 39, 69, 29, 39, "iron_block")
d.set(70, 28, 39, "lever[face=floor,facing=south]")
d.loot(74, 28, 40, "tools", "west")
d.set(68, 28, 40, stairs("wood", "west"))


def zigzag(x, z, levels, y=0, start="south", rail="iron_bars", posts=True):
    """An open staircase 4 wide and 9 long, a flight for every five layers, first north and then back again."""
    level = y
    for n in range(levels):
        north = (n % 2 == 0) == (start == "south")
        lane = x if n % 2 == 0 else x + 2
        for i in range(5):
            for w in (0, 1):
                pz = z + 6 - i if north else z + 2 + i
                d.set(lane + w, level + 1 + i, pz, stairs("wood", "north" if north else "south"))
                d.set(lane + w, level + i, pz, stairs("wood", "south" if north else "north", top=True)) if i or n else None
            outer = lane if n % 2 == 0 else lane + 1
            d.set(x - 1 if n % 2 == 0 else x + 4, level + 2 + i, z + 6 - i if north else z + 2 + i, rail)
            d.set(x - 1 if n % 2 == 0 else x + 4, level + 1 + i, z + 6 - i if north else z + 2 + i, "trim")
        level += 5
        a, b = (z, z + 1) if north else (z + 7, z + 8)
        d.box(x, level, a, x + 3, level, b, "wood")
        far = z - 1 if north else z + 9
        d.box(x - 1, level, far, x + 4, level, far, "trim")
        d.box(x - 1, level + 1, far, x + 4, level + 1, far, rail)
        for px in (x - 1, x + 4):
            d.box(px, level, a, px, level, b, "trim")
            d.box(px, level + 1, a, px, level + 1, b, rail)
    if posts:
        for px in (x - 1, x + 4):
            for pz in (z - 1, z + 9):
                d.box(px, 1, pz, px, level + 1, pz, "trim_wall")
                d.set(px, 1, pz, "foundation")
    return level


zigzag(61, 37, 4)                                          # West of the tower: up to its walkway
d.box(65, 21, 44, 66, 21, 45, "wood")
for z in (44, 45):
    d.clear(65, 22, z, 66, 23, z)
for i in range(6):                                                   # And on to the winding house
    d.set(76, 22 + i, 40 + i, stairs("wood", "south"))
    d.set(76, 21 + i, 40 + i, stairs("wood", "north", top=True)) if i else None
    d.set(77, 23 + i, 40 + i, "iron_bars")
    d.set(77, 22 + i, 40 + i, "trim")
d.clear(75, 28, 45, 75, 28, 45)

# The skip hoist: buckets went up this slope from the coal heap
for i in range(27):
    z = 9 + i
    y = 1 + round(i * 1.0)
    if z > 34:
        break
    for x in (70, 72):
        d.set(x, y, z, "trim")
        d.set(x, y + 1, z, stairs("trim", "south"))
    d.set(71, y, z, slab("wood", top=True))
    if i % 6 == 5:
        for x in (70, 72):
            d.box(x, 1, z, x, y - 1, z, "trim_wall")
            d.set(x, 1, z, "foundation")
        d.set(71, y - 1, z, "trim")
d.box(70, 13, 20, 72, 14, 21, "iron_block")                            # A bucket on its way
d.box(71, 14, 20, 71, 14, 21, "coal_block")
for x in range(62, 81):                                              # The heap
    for z in range(1, 19):
        top = 5.2 - math.hypot((x - 72) * 0.62, (z - 7) * 0.8)
        if x > 78 or d.get(x, 1, z):
            continue
        for y in range(1, round(top) + 1):
            if d.get(x, y, z) is None:
                d.set(x, y, z, "coal_block" if (x * 3 + y + z * 5) % 4 else BLACK)
        if top > -1.5:
            d.set(x, 0, z, BLACK if top > 0 or (x * 7 + z) % 3 else "gravel")
for z in range(2, 13):                                               # Its bay of old sleepers
    d.box(63, 1, z, 63, 2 + (z % 3 == 0), z, "wood_log[axis=z]")
    d.box(79, 1, z, 79, 2 + (z % 3 == 1), z, "wood_log[axis=z]")
# An oil tank on its own feet, for the engines that no longer burned coal
d.cylinder(75, 0, 25, 5.4, 0, "paving_2")
d.cylinder(75, 1, 25, 3.4, 7, BLACK)
d.cylinder(75, 1, 25, 4.4, 7, "accent", hollow=True)
d.cylinder(75, 1, 25, 4.4, 1, "foundation", hollow=True)
for y in (3, 6):
    d.cylinder(75, y, 25, 4.6, y, "trim", inner=3.6)
d.cylinder(75, 8, 25, 4.4, 8, "trim")
d.cylinder(75, 9, 25, 3.2, 9, slab("trim"))
d.cylinder(75, 9, 25, 4.4, 9, "iron_bars", inner=3.6)
for y in range(1, 10):
    d.set(75, y, 30, "ladder[facing=south]")
    d.set(75, y, 29, "accent") if y < 9 else None
d.box(76, 1, 30, 76, 2, 30, "polished_basalt[axis=y]")
d.box(77, 2, 30, 80, 2, 30, "polished_basalt[axis=x]")
d.box(80, 1, 30, 80, 3, 30, "polished_basalt[axis=y]")
d.set(80, 4, 30, "hopper[facing=down]")

# ------------------------------------------------------------------------------------------------ Trains on the sidings


def on(siding, z):
    """A pen for a wagon whose north end stands at z."""
    return Pen(siding, 0, z, 1)


def buffer_stop(x, z):
    d.box(x - 1, 1, z, x + 1, 2, z, "red_concrete")
    for dx in (-2, 2):
        d.box(x + dx, 1, z, x + dx, 3, z, log("wood_beam"))
        d.set(x + dx, 1, z - 1, stairs("wood", "south"))
    d.box(x - 1, 3, z, x + 1, 3, z, slab("wood"))


snow_plough(on(S1, 3))
diesel(on(S1, 62))
tank(on(S2, 2), 10, WHITE, "smooth_quartz", "red_concrete")
flat(on(S2, 13), 11)
container(S2, 3, 14, "cyan", 1, open=True, along=9)
hopper(on(S2, 25), 9, "red_terracotta", "coal_block")
cattle(on(S2, 35), 9)
crane_wagon(on(S2, 63))

buffer_stop(S3, 8)
flat(on(S3, 12), 11)
logs(on(S3, 24), 10)
cage(on(S3, 35), 9)
show_wagon(on(S3, 45), 9)
p = on(S3, 63)
van(p, 11, "wood", "wood_beam", opens=(1, -1))
p.box(1, 3, -1, 2, 4, 1, "barrel[facing=up]")
p.box(8, 3, -1, 9, 3, 1, "hay_block[axis=x]")
p.set(9, 4, 0, "hay_block[axis=z]")
p = on(S3, 75)
tank(p, 9, "wood", None, "waxed_cut_copper")                          # A wine cask on wheels

buffer_stop(S4, 7)
hopper(on(S4, 9), 8, "blue_terracotta", "raw_iron_block")
p = on(S4, 18)
van(p, 11, "brown_terracotta", "wood_beam", opens=(-1,), cargo="dock")
p.box(1, 3, -1, 2, 5, 1, "barrel[facing=east]")
p.box(8, 3, -1, 9, 4, 0, "red_shulker_box")
p.set(9, 3, 1, "loot:warehouse[facing=west]")
p = on(S4, 30)
van(p, 11, "green_terracotta", "wood_beam", opens=(-1, 1), cargo="dock")   # Rows of bunks: this one carried people
for u in (1, 8):
    for v in (-1, 1):
        p.set(u, 3, v, "white_bed[facing=west,part=head]")
        p.set(u + 1, 3, v, "white_bed[facing=west,part=foot]")
        p.set(u, 5, v, slab("wood"))
        p.set(u + 1, 5, v, slab("wood"))
p.set(3, 3, 1, "white_shulker_box")
p.set(3, 3, -1, "cauldron")
p = on(S4, 42)
van(p, 11, WHITE, "light_blue_concrete", roof="smooth_quartz", opens=(-1,), cargo="dock")   # Ice and fish
p.box(1, 3, -1, 2, 4, 1, "packed_ice")
p.box(8, 3, -1, 9, 3, 1, "blue_ice")
p.set(8, 4, 0, "barrel[facing=up]")
p.set(9, 4, -1, "barrel[facing=up]")
p.set(3, 3, 1, "loot:kitchen[facing=east]")
p = on(S4, 54)
flat(p, 11)
car(Pen(S4, 3, 56, 1), "red")
car(Pen(S4, 3, 60, 1), "light_blue")
brake_van(on(S4, 67))

# ------------------------------------------------------------------------------------------------ The gantry crane

for z in (14, 21):
    for x, side in ((88, 1), (101, -1)):
        d.box(x, 1, z, x, 13, z, "accent")
        d.set(x, 1, z, "foundation")
        d.set(x + side, 12, z, stairs("trim", "west" if side > 0 else "east", top=True))
for x in (88, 101):
    d.box(x, 2, 14, x, 2, 21, "trim")
    for i in range(6):
        d.set(x, 4 + i, 15 + i, "trim_wall")
        d.set(x, 9 - i, 15 + i, "trim_wall")
for z in (14, 21):
    d.box(83, 13, z, 109, 13, z, "trim")
    d.box(83, 14, z, 109, 14, z, "accent")
    for x in range(84, 109, 3):
        d.set(x, 15, z, "trim_wall")
        d.set(x + 1, 16, z, "trim")
        d.set(x - 1, 16, z, "trim")
        d.set(x, 16, z, "trim")
for x in (83, 109):
    d.box(x, 13, 14, x, 14, 21, "trim")
d.box(95, 15, 14, 100, 15, 21, "wood")                                # The trolley with its cabin
d.box(96, 16, 16, 99, 18, 19, "wall")
d.box(96, 17, 17, 99, 17, 18, PANE)
d.box(97, 16, 17, 98, 18, 18, "air")
d.box(98, 16, 19, 98, 17, 19, "air")
d.gable_roof(95, 15, 100, 20, 19, ridge="x", gable=None)
d.set(97, 16, 17, "lever[face=floor,facing=north]")
for x in (97, 99):
    for z in (16, 19):
        d.box(x, 10, z, x, 14, z, "iron_chain[axis=y]")
d.box(97, 9, 16, 99, 9, 19, "iron_bars")
container(98, 6, 13, "orange", 1, along=9)
for y in range(3, 16):
    d.set(101, y, 13, "ladder[facing=north]")
    d.set(101, y, 14, "accent")
d.clear(101, 1, 13, 101, 2, 13)
for y in (1, 2):
    d.set(101, y, 13, "ladder[facing=north]")
d.box(100, 15, 13, 102, 15, 13, "wood")
d.set(101, 15, 13, "ladder[facing=north]")
d.box(99, 15, 13, 100, 15, 13, "wood")

# Steel boxes stacked in the corner; the top one has a door
for x, y, z, colour, turns, along, opened in ((110, 1, 3, "red", 0, 8, False), (110, 1, 7, "blue", 0, 8, False), (110, 1, 11, "green", 0, 8, True), (110, 4, 5, "yellow", 0, 8, False), (112, 1, 15, "purple", 0, 6, False), (110, 4, 9, "white", 0, 7, True)):
    container(x, y, z, colour, turns, opened, along)
d.loot(111, 4, 9, "warehouse", "east")

# ------------------------------------------------------------------------------------------------ The goods shed

GX1, GZ1, GX2, GZ2 = 109, 28, 118, 76
M1, M2 = 52, 62                                                      # The middle block
d.box(108, 1, 18, GX2, 2, GZ2, "foundation")
d.box(108, 2, 18, GX2, 2, GZ2, "paving")
for z in range(18, GZ2 + 1):
    d.set(108, 2, z, "yellow_terracotta" if z % 4 < 2 else BLACK)
for i in range(2):
    d.set(108, 2 - i, 17 - i, stairs("trim", "south"))
    d.box(108, 1, 77 + 0, 108, 1, 77, "foundation")
    d.set(108, 2 - i, 77 + i, stairs("trim", "north"))
d.walls(GX1, 3, GZ1, GX2, 8, GZ2, "wall")
d.box(GX1 + 1, 2, GZ1 + 1, GX2 - 1, 2, GZ2 - 1, "floor")
for z in range(GZ1, GZ2 + 1, 4):                                     # Piers in and out, clerestory windows between
    d.box(GX1, 3, z, GX1, 8, z, "accent")
    d.box(GX2, 1, z, GX2, 8, z, "accent")
    d.box(119, 1, z, 119, 7, z, "accent")
    d.set(119, 1, z, "foundation")
    d.set(119, 8, z, slab("trim"))
    if z < GZ2:
        for x in (GX1, GX2):
            d.box(x, 6, z + 1, x, 7, z + 3, PANE)
        d.box(119, 5, z + 1, 119, 5, z + 3, slab("trim", top=True))
d.gable_roof(108, GZ1 - 1, 119, M1, 9, ridge="z")
d.gable_roof(108, M2, 119, GZ2 + 1, 9, ridge="z")
for z in range(GZ1 + 2, GZ2 - 2):                                     # Skylights
    if z % 8 in (3, 4, 5) and not M1 - 2 < z < M2 + 2:
        for x in (112, 115):
            d.set(x, 13, z, "glass")
            d.clear(x, 12, z, x, 12, z) if d.get(x, 12, z) else None
for z in (GZ1, GZ2):                                                  # Windows in the gables
    d.box(112, 9, z, 115, 11, z, PANE)
    d.box(112, 12, z, 115, 12, z, "trim")
    d.box(112, 4, z, 115, 6, z, PANE)
    d.box(112, 7, z, 115, 7, z, "trim")
d.box(112, 3, GZ1, 115, 5, GZ1, "air")
d.box(111, 6, GZ1 - 1, 116, 6, GZ1 - 1, slab("trim"))
for z in (35, 47, 68, 41):                                            # Doors on the dock, slid open, and to the street
    if z != 41:
        d.box(GX1, 3, z - 1, GX1, 5, z + 1, "air")
        d.box(GX1, 6, z - 2, GX1, 6, z + 2, "trim")
        d.box(GX1 + 1, 3, z + 2, GX1 + 1, 5, z + 3, "wood")
for z in (34, 46, 70):
    d.box(GX2, 3, z - 1, GX2, 5, z + 1, "wood")
    d.box(GX2, 4, z - 1, GX2, 4, z + 1, log("wood_beam", "z"))
    d.box(GX2, 1, z - 1, GX2, 2, z + 1, BLACK)
    d.box(119, 6, z - 2, 119, 6, z + 2, slab("roof"))
for z in range(20, GZ2 + 1):                                          # An awning over the edge of the dock
    if z > GZ1 - 2 and not M1 - 1 < z < M2 + 1:
        d.set(108, 8, z, slab("roof", top=True))
        if z % 4 == 0:
            d.set(108, 7, z, stairs("trim", "east", top=True))

# The middle block, three storeys over the dock, where the footbridge comes in
d.walls(108, 3, M1, GX2, 15, M2, "wall")
d.clear(109, 3, M1 + 1, GX2 - 1, 15, M2 - 1)
for x in (108, GX2):
    for z in (M1, M2):
        d.box(x, 3, z, x, 15, z, "accent")
for level in (6, 10):
    d.box(109, level, M1 + 1, GX2 - 1, level, M2 - 1, "floor")
d.walls(108, 6, M1, GX2, 6, M2, "trim")
d.walls(108, 10, M1, GX2, 10, M2, "trim")
d.box(109, 15, M1 + 1, GX2 - 1, 15, M2 - 1, "wood")
d.hip_roof(107, M1 - 1, 119, M2 + 1, 16, height=4)
d.box(111, 20, 56, 115, 20, 58, "roof")
d.box(111, 21, 56, 115, 22, 58, lambda x, y, z: "accent" if x in (111, 115) and z != 57 else PANE)
d.box(112, 21, 57, 114, 22, 57, "air")
d.hip_roof(110, 55, 116, 59, 23)
for y in (7, 11):
    for z in (54, 60):
        d.box(108, y + 1, z - 1, 108, y + 2, z + 1, PANE)
        d.box(GX2, y + 1, z - 1, GX2, y + 2, z + 1, PANE)
        d.box(107, y, z - 1, 107, y, z + 1, slab("trim", top=True)) if y == 7 else None
        d.box(119, y, z - 1, 119, y, z + 1, slab("trim", top=True))
d.box(GX2, 8, 56, GX2, 13, 58, PANE)
d.box(GX2, 14, 56, GX2, 14, 58, "trim")
for z in (M1, M2):
    d.box(112, 3, z, 114, 5, z, "air")
    d.box(112, 11, z, 114, 13, z, PANE)
d.box(108, 3, 56, 108, 5, 58, "air")
d.box(108, 4, 53, 108, 5, 54, PANE)
d.box(108, 4, 60, 108, 5, 61, PANE)
d.flight(116, 3, 61, "north", 4, 2)
d.flight(116, 7, 57, "north", 4, 2)
d.box(115, 7, 58, 115, 7, 61, "wood_fence")
d.box(115, 11, 54, 115, 11, 57, "wood_fence")
d.box(115, 11, 58, 117, 11, 58, "wood_fence")

d.box(113, 11, 57, 113, 19, 57, "wood_beam")                          # Rungs to the lantern, for whoever watched the trains
for y in range(11, 21):
    d.set(112, y, 57, "ladder[facing=west]")

# Ground floor of the block: the scales and the clerk. Above it the office, and a loft for letters
d.box(110, 2, 54, 112, 2, 56, "iron_block")
d.box(110, 3, 53, 110, 5, 53, "iron_block")
d.set(110, 5, 54, "polished_blackstone_button[face=wall,facing=south]")
case = ["barrel[facing=up]", "brown_shulker_box", "barrel[facing=east]", "wood", "hay_block[axis=y]", "red_shulker_box", "barrel[facing=south]", "white_wool", "light_gray_shulker_box", "wood_beam[axis=x]"]


def goods(x1, z1, x2, z2, height, kinds, y=3):
    """A pile that somebody stacked with care and somebody else took from in a hurry."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            top = height - (x * 5 + z * 3) % 3 % 2 - ((x * 3 + z * 7) % 5 == 0)
            for h in range(max(1, top)):
                d.set(x, y + h, z, kinds[(x * 3 + z * 5 + h * 2) % len(kinds)])


lining(109, 53, 114, 61, 6, 3, "white_terracotta", "green_terracotta")
counter(109, 57, 111, 57, 7, "north")
d.set(110, 7, 58, stairs("wood", "south"))
d.set(109, 8, 57, "white_carpet")
d.set(111, 8, 57, "bell[attachment=floor,facing=north]")
d.box(110, 7, 61, 113, 8, 61, "chiseled_bookshelf[facing=north]")
d.loot(114, 7, 61, "office", "north")
d.box(109, 7, 53, 109, 8, 54, "iron_block")
bench(111, 53, 113, 53, 7, "south")
d.set(112, 9, 57, LAMP)
lining(109, 53, 114, 61, 10, 4, "white_terracotta", "light_blue_terracotta")
for z in (54, 56, 60):                                                # Pigeonholes for the letters
    d.box(111, 11, z, 113, 12, z, "chiseled_bookshelf[facing=south]")
d.set(111, 13, 56, "white_carpet")
d.box(109, 11, 61, 110, 11, 61, "white_wool")
d.set(109, 12, 61, "brown_wool")
d.loot(114, 11, 53, "books", "south")
d.set(114, 14, 58, LAMP)

# North hall: goods by the row
goods(111, 30, 112, 32, 3, ["barrel[facing=up]", "barrel[facing=east]"])
goods(115, 30, 117, 31, 2, ["hay_block[axis=y]", "hay_block[axis=x]"])
goods(115, 38, 117, 41, 3, ["red_shulker_box", "cyan_shulker_box", "wood"])
goods(111, 39, 112, 42, 3, ["wood_beam[axis=x]", "wood", "barrel[facing=up]"])
goods(116, 48, 117, 50, 3, ["white_wool", "light_gray_wool", "brown_wool"])
d.box(111, 3, 50, 112, 4, 50, "waxed_copper_block")
d.set(113, 3, 50, "waxed_cut_copper")
for x, z in ((114, 35), (113, 45)):                                   # Sack trucks
    d.set(x, 3, z, slab("wood", top=True))
    d.set(x, 3, z + 1, "wood_fence")
    d.set(x, 4, z, "barrel[facing=up]")
d.box(116, 3, 43, 117, 3, 43, "black_shulker_box")                    # A piano nobody claimed
d.loot(117, 3, 33, "warehouse", "west")
d.set(110, 3, 44, "jukebox")
for z in (32, 38, 44, 50, 66, 72):                                    # Tie beams and lamps
    d.box(GX1 + 1, 9, z, GX2 - 1, 9, z, log("wood_beam", "x"))
    d.set(113, 8, z, LAMP)
# South hall: beds in rows, chalk numbers over them, for those who waited for a train
COLOURS = ["white", "gray", "white", "brown", "light_gray", "white", "blue", "white"]
for i, z in enumerate((64, 66, 71, 73, 75)):
    d.bed(116, 3, z, "east", COLOURS[i])
    d.bed(112, 3, z, "west", COLOURS[(i + 3) % 8]) if z not in (66,) else None
for z in (65, 72, 74):
    d.set(117, 3, z, "wood")
    d.set(117, 4, z, "white_candle[candles=1,lit=false]" if z != 72 else "potted_dandelion")
d.set(111, 3, 74, "brown_shulker_box")
d.set(111, 3, 72, "red_shulker_box")
d.set(110, 3, 63, "water_cauldron[level=1]")
d.box(114, 3, 75, 114, 5, 75, "white_wool")
d.loot(111, 3, 65, "medical", "east")
# The open end of the dock
goods(115, 20, 117, 22, 2, ["barrel[facing=up]", "wood"])
goods(111, 24, 112, 25, 2, ["wood_log[axis=x]", "wood_log[axis=z]"])
d.box(114, 3, 25, 114, 6, 25, "wood_fence")
d.box(114, 7, 25, 114, 7, 25, "wood")
d.box(111, 7, 25, 113, 7, 25, "wood_beam[axis=x]")
d.box(111, 5, 25, 111, 6, 25, "iron_chain[axis=y]")
for z in (18, 27):
    d.set(118, 3, z, "trim_wall")
d.box(118, 3, 18, 118, 3, 27, "wood_fence")
d.box(109, 3, 18, 118, 3, 18, "wood_fence")

# ------------------------------------------------------------------------------------------------ The footbridge, with the signals on it

zigzag(75, 50, 2)
d.box(79, 10, 57, 108, 10, 58, "wood")
for z in (56, 59):
    d.box(80, 10, z, 107, 10, z, "trim")
    d.box(80, 9, z, 107, 9, z, "accent")
    for x in range(80, 108):
        d.set(x, 11, z, "iron_bars" if x % 4 else "trim_wall")
d.clear(79, 11, 57, 80, 13, 58)
d.clear(107, 11, 57, 108, 13, 58)
d.box(108, 11, 57, 108, 12, 58, "air")
d.set(79, 10, 57, "wood")
d.set(79, 10, 58, "wood")
for x in (87, 94, 101):
    d.box(x, 1, 56, x, 8, 56, "accent")
    d.box(x, 1, 59, x, 8, 59, "accent")
    d.box(x, 5, 57, x, 5, 58, "trim")
    for z in (56, 59):
        d.set(x, 1, z, "foundation")
        d.set(x - 1, 8, z, stairs("trim", "east", top=True))
        d.set(x + 1, 8, z, stairs("trim", "west", top=True))
for x, down in ((S1, True), (S2, False), (S3, False), (S4, True)):    # One mast over each track; two arms say go
    d.box(x, 11, 59, x, 15, 59, "trim_wall")
    d.set(x, 16, 59, slab("trim"))
    for i in range(1, 4):
        d.set(x + i, 15 - (i if down else 0), 59, WHITE if i == 2 else "red_concrete")
    d.set(x - 1, 14, 59, LAMP)
    d.set(x - 1, 13, 59, LAMP)

# ------------------------------------------------------------------------------------------------ The erecting shop and its neighbours

HX1, HZ1, HX2, HZ2 = 33, 80, 49, 113                                  # The high hall, round the track from the turntable
EAVES = 13
d.box(3, 0, HZ1, HX2, 0, HZ2, "paving_2")
d.box(HX1 + 1, 0, HZ1 + 1, HX2 - 1, 0, HZ2 - 1, "paving")
for z in range(HZ1 - 6, 105):                                        # The track again, now set into the floor
    for x in (CX - 1, CX + 1):
        d.set(x, 0, z, "polished_andesite")
d.walls(HX1, 1, HZ1, HX2, EAVES, HZ2, "wall")
d.walls(HX1, 1, HZ1, HX2, 1, HZ2, "foundation")


def slope(x):
    """Half layers again: a roof that rises three in four towards the middle."""
    return EAVES * 2 + 1 + round((8.5 - abs(x - CX)) * 1.5)


for x in range(HX1 - 1, HX2 + 2):
    for z in range(HZ1 - 1, HZ2 + 2):
        height = slope(x)
        glazed = abs(x - CX) in (3, 4, 5) and z % 6 not in (0, 1) and HZ1 < z < HZ2
        d.set(x, height // 2, z, "glass" if glazed else "roof")
        if height % 2 and not glazed:
            d.set(x, height // 2 + 1, z, slab("roof"))
        if z in (HZ1, HZ2) and HX1 < x < HX2:
            d.box(x, EAVES + 1, z, x, height // 2 - 1, z, "wall") if height // 2 - 1 > EAVES else None
        if z in (HZ1 - 1, HZ2 + 1) and HX1 <= x <= HX2:
            d.set(x, height // 2 - 1, z, "trim")
ridge = slope(CX) // 2
for z in range(HZ1 + 3, HZ2 - 2):                                     # A lantern on the ridge
    for x in (CX - 1, CX + 1):
        d.set(x, ridge + 1, z, "iron_bars" if z % 5 else "accent")
        d.set(x, ridge + 2, z, stairs("roof", "east" if x < CX else "west"))
    d.set(CX, ridge + 2, z, "roof")
    d.set(CX, ridge + 1, z, "accent" if z in (HZ1 + 3, HZ2 - 3) else None)
    d.clear(CX, ridge, z, CX, ridge, z) if HZ1 + 3 < z < HZ2 - 3 else None
for z in range(HZ1 + 5, HZ2 - 2, 6):                                  # Trusses
    d.box(HX1 + 1, EAVES, z, HX2 - 1, EAVES, z, log("wood_beam", "x"))
    for x in (CX - 4, CX, CX + 4):
        d.box(x, EAVES + 1, z, x, slope(x) // 2 - 1, z, "wood_fence")

# The great door to the yard, and the window over it
d.box(CX - 4, 1, HZ1, CX + 4, 9, HZ1, "air")
for x in (CX - 5, CX + 5):
    d.box(x, 1, HZ1, x, 10, HZ1, "trim")
    d.box(x, 1, HZ1 - 1, x, 10, HZ1 - 1, "accent")
    d.set(x, 1, HZ1 - 1, "foundation")
d.box(CX - 5, 10, HZ1, CX + 5, 10, HZ1, "trim")
d.box(CX - 5, 10, HZ1 - 1, CX + 5, 10, HZ1 - 1, stairs("trim", "south", top=True))
for side in (-1, 1):                                                 # Its leaves stand open against the wall
    for i in range(4):
        x = CX + side * (5 + 0) + side * i
        d.box(x + side, 1, HZ1 - 1 - (i > 2), x + side, 8, HZ1 - 1 - (i > 2), lambda x, y, z: log("wood_beam", "x") if y in (1, 5, 8) else "wood") if i < 3 else None
for x in range(CX - 4, CX + 5):
    d.box(x, 12, HZ1, x, 15 - (abs(x - CX) > 2), HZ1, PANE if abs(x - CX) not in (2,) else "trim")


def arched(plane, axis, a1, a2, y1, y2, glass=PANE, sill=True, out=1):
    """A window with an arched head in a wall on x = plane or z = plane; `out` is the way out."""
    def put(a, y, o, block):
        d.set(a if axis == "z" else plane + o, y, plane + o if axis == "z" else a, block)
    low, high = ("west", "east") if axis == "z" else ("north", "south")
    inward = {("z", 1): "north", ("z", -1): "south", ("x", 1): "west", ("x", -1): "east"}[axis, out]
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, glass)
        put(a, y2 + 1, 0, "trim")
        put(a, y2 + 1, out, slab("trim"))
        if sill:
            put(a, y1 - 1, out, stairs("trim", inward, top=True))
    put(a1, y2, 0, stairs("trim", low, top=True))
    put(a2, y2, 0, stairs("trim", high, top=True))


# The gable to the street: three tall windows between piers, a round one above
for x in (33, 38, 44, 49):
    d.box(x, 1, HZ2 + 1, x, 13, HZ2 + 1, "accent")
    d.set(x, 1, HZ2 + 1, "foundation")
    d.set(x, 14, HZ2 + 1, slab("trim")) if d.get(x, 14, HZ2 + 1) is None else None
arched(HZ2, "z", 34, 37, 3, 9)
arched(HZ2, "z", 39, 43, 3, 11)
arched(HZ2, "z", 45, 48, 3, 9)
d.box(40, 3, HZ2, 40, 10, HZ2, "trim_wall")
d.box(42, 3, HZ2, 42, 10, HZ2, "trim_wall")
for y in (6,):
    d.box(34, y, HZ2, 48, y, HZ2, lambda x, y, z: "trim" if d.get(x, y, z) == PANE else None)
for x in range(CX - 2, CX + 3):
    for y in range(14, 19):
        far = math.hypot(x - CX, y - 16)
        if far <= 2.4:
            d.set(x, y, HZ2, "trim" if far > 1.6 else PANE)
d.box(34, 13, HZ2 + 1, 48, 13, HZ2 + 1, stairs("trim", "north", top=True))
for z in range(84, 113, 6):                                          # East side, to the court
    arched(HX2, "x", z, z + 3, 3, 9)
    d.box(HX2 + 1, 1, z - 1, HX2 + 1, 12, z - 1, "accent")
    d.set(HX2 + 1, 1, z - 1, "foundation")
    d.set(HX2 + 1, 13, z - 1, slab("trim"))
d.box(HX2, 1, 97, HX2, 3, 98, "air")
d.box(HX2, 1, 96, HX2, 9, 99, lambda x, y, z: "trim" if z in (96, 99) and y < 5 or y == 4 else None)
doors(HX2, 97, 0, "west", 2, open=True)
d.box(HX2 + 1, 5, 96, HX2 + 2, 5, 99, slab("roof"))

# ---- The low shops, under a roof like a saw
LX1, LX2, LTOP = 3, 32, 6
d.walls(LX1, 1, HZ1, LX2 + 1, LTOP, HZ2, lambda x, y, z: "wall" if x < LX2 + 1 else None)
d.walls(LX1, 1, HZ1, LX2, 1, HZ2, lambda x, y, z: "foundation" if x < LX2 else None)
d.clear(LX2, 1, HZ1 + 1, LX2, LTOP, HZ2 - 1)
d.box(LX1 + 1, 0, HZ1 + 1, 17, 0, 95, "cobbles")
d.box(LX1 + 1, 0, 96, 17, 0, HZ2 - 1, "floor")
tiles(18, HZ1 + 1, LX2, HZ2 - 1, 0, "light_gray_concrete", "polished_andesite")
TEETH = [(80, 87), (88, 95), (96, 103), (104, 113)]
for z1, z2 in TEETH:
    for z in range(z1, z2 + 1):
        depth = z - z1
        height = 2 * 11 - round(depth * (8 / (z2 - z1)))              # From layer 11 down to 7
        for x in range(LX1 - 1, LX2 + 1):
            edge = x == LX1 - 1
            d.set(x, height // 2, z, "roof")
            if height % 2:
                d.set(x, height // 2 + 1, z, slab("roof"))
            if x == LX1:
                d.box(x, LTOP + 1, z, x, height // 2 - 1, z, "wall")
    for x in range(LX1, LX2 + 1):                                    # The upright side, all glass, looks north
        for y in range(LTOP + 1, 11):
            d.set(x, y, z1, "accent" if (x - LX1) % 5 == 4 or x == LX1 else "trim" if y in (LTOP + 1,) else PANE)
    d.box(LX1 - 1, 11, z1 - 1, LX2, 11, z1 - 1, slab("roof", top=True)) if z1 > 80 else d.box(LX1 - 1, 11, 79, LX2, 11, 79, slab("roof", top=True))
d.box(LX1, LTOP + 1, HZ2, LX2, LTOP + 1, HZ2, "trim")
d.box(LX1, LTOP + 1, HZ2 + 1, LX2, LTOP + 1, HZ2 + 1, stairs("trim", "north", top=True))
for x in range(3, 33, 5):                                             # To the street: piers and windows
    d.box(x, 1, HZ2 + 1, x, LTOP, HZ2 + 1, "accent")
    d.set(x, 1, HZ2 + 1, "foundation")
    if x not in (18,):
        arched(HZ2, "z", x + 1, min(32, x + 4), 3, 5)
d.box(19, 1, HZ2, 22, 4, HZ2, "air")
d.box(19, 5, HZ2, 22, 5, HZ2, "trim")
d.box(18, 6, HZ2 + 1, 23, 6, HZ2 + 2, slab("roof"))
d.box(19, 1, HZ2, 20, 4, HZ2, lambda x, y, z: log("wood_beam", "x") if y in (1, 4) else "wood")
for z in range(80, 114, 5):
    d.box(LX1 - 1, 1, z, LX1 - 1, LTOP, z, "accent")
    d.set(LX1 - 1, 1, z, "foundation")
    if z < 110:
        arched(LX1, "x", z + 1, z + 4, 3, 5, out=-1) if z != 90 else None
for z in (80,):
    for x in (6, 12, 24):
        arched(z, "z", x, x + 3, 3, 5, out=-1)
d.box(19, 1, 80, 21, 3, 80, "air")
d.box(18, 4, 80, 22, 4, 80, "trim")

# The smithy's hearth and the great chimney
d.box(1, 1, 90, 5, 10, 94, "accent")
d.box(1, 1, 90, 5, 2, 94, "foundation")
for y1, y2, half in ((11, 20, 2), (21, 34, 1.9)):
    for y in range(y1, y2 + 1):
        for x in range(1, 6):
            for z in range(90, 95):
                a, b = abs(x - 3), abs(z - 92)
                if max(a, b) == 2 and a + b < 4 or half == 2 and a + b == 3:
                    d.set(x, y, z, "wall" if y % 6 else "trim")
for x in range(1, 6):
    for z in range(90, 95):
        a, b = abs(x - 3), abs(z - 92)
        if max(a, b) == 2:
            d.set(x, 11, z, slab("trim"))
            if a + b < 4:
                d.set(x, 35, z, "trim")
                d.set(x, 32, z, "accent")
                d.set(x, 36, z, slab("trim"))
for z in (91, 92, 93):
    d.box(0, 34, z, 0, 34, z, stairs("trim", "east", top=True))
    d.box(6, 34, z, 6, 34, z, stairs("trim", "west", top=True))
for x in (2, 3, 4):
    d.set(x, 34, 89, stairs("trim", "south", top=True))
    d.set(x, 34, 95, stairs("trim", "north", top=True))



def hang(x, z, y=5):
    """A lamp on a chain from whatever is above."""
    d.set(x, y, z, LAMP)
    for up in range(y + 1, y + 9):
        if d.get(x, up, z) is not None:
            break
        d.set(x, up, z, "iron_chain[axis=y]")


# ---- In the high hall
for x in (HX1 + 1, HX2 - 1):                                          # Runways and the travelling crane
    for z in range(HZ1 + 2, HZ2 - 1, 6):
        d.box(x, 1, z, x, 9, z, "accent")
        d.set(x, 1, z, "foundation")
    d.box(x, 10, HZ1 + 1, x, 10, HZ2 - 1, "trim")
for z in (90, 95):
    d.box(HX1 + 1, 11, z, HX2 - 1, 11, z, "yellow_concrete")
    for x in range(HX1 + 2, HX2 - 1, 3):
        d.set(x, 11, z, BLACK)
for x in (HX1 + 1, HX2 - 1):
    d.box(x, 11, 89, x, 11, 96, "iron_block")
d.box(CX - 1, 12, 90, CX + 1, 12, 95, "iron_block")
d.set(CX, 12, 92, "polished_basalt[axis=x]")
for z in (90, 95):
    for x in (CX - 1, CX + 1):
        d.box(x, 9, z, x, 10, z, "iron_chain[axis=y]")
for z in range(88, 98):                                               # The boiler hangs in it
    block = IRON if z > 95 else "waxed_cut_copper" if z in (89, 92, 95) else "red_nether_bricks"
    stair = IRON if z > 95 else "waxed_cut_copper" if z in (89, 92, 95) else "red_nether_brick"
    for v, side in ((-1, "east"), (1, "west")):
        d.set(CX + v, 8, z, stairs(stair, side))
        d.set(CX + v, 6, z, stairs(stair, side, top=True))
        d.set(CX + v, 7, z, block)
    d.box(CX, 6, z, CX, 8, z, block)
d.set(CX, 9, 93, "waxed_copper_block")
for y in range(1, 11):                                               # Rungs to the crane
    d.set(HX1 + 2, y, 94, "ladder[facing=east]")
d.box(CX, 7, 98, CX, 7, 98, "waxed_copper_trapdoor[facing=south,half=bottom,open=true]")
for z in range(86, 99):                                               # Below it the frame, on jacks, without its wheels
    d.set(CX - 1, 2, z, IRON)
    d.set(CX + 1, 2, z, IRON)
    d.set(CX, 2, z, IRON if z in (86, 90, 94, 98) else None)
for z in (87, 92, 97):
    for x in (CX - 1, CX + 1):
        d.set(x, 1, z, "wood_log[axis=y]")
d.box(CX - 2, 2, 98, CX + 2, 2, 98, "red_concrete")
d.box(CX - 2, 2, 86, CX + 2, 2, 86, IRON)
for i, z in enumerate((101, 104)):                                   # And here they are
    p = Pen(CX, 0, z, 1)
    for v in (-1, 1):
        wheel(p, 0, v)
    p.set(0, 2, 0, BASALT)
p = Pen(45, 0, 108, 1)
wheel(p, 0, 0)
d.box(39, 1, 91, 39, 1, 93, "wood_slab[type=top]")
d.box(36, 1, 84, 37, 1, 90, "wood_slab[type=top]")                    # Parts laid out in the order they came off
for i, what in enumerate(("lightning_rod[facing=north]", "waxed_copper_grate", "iron_trapdoor[facing=north,half=bottom,open=false]", "hopper[facing=down]", "waxed_cut_copper", "lightning_rod[facing=east]", "cauldron")):
    d.set(36, 2, 84 + i, what)
    d.set(37, 2, 84 + i, ("stone_button[face=floor,facing=north]", "iron_chain[axis=z]", None, "lever[face=floor,facing=east]")[i % 4])
for z in (86, 92, 110):
    d.box(HX2 - 2, 1, z, HX2 - 1, 1, z + 1, "barrel[facing=up]")
d.set(HX2 - 2, 2, 86, "barrel[facing=up]")
d.loot(HX2 - 1, 1, 104, "tools", "west")
counter(HX2 - 1, 105, HX2 - 1, 107, 1, "west")
d.set(HX2 - 1, 2, 106, "grindstone[face=floor,facing=west]")
for z in (88, 100, 106):
    for x in (CX - 4, CX + 4):
        d.set(x, EAVES - 1, z // 6 * 6 + 1, LAMP)

# The foreman looks down on it all from a box on posts
d.box(34, 5, 105, 38, 5, 112, "floor")
d.box(39, 5, 105, 39, 5, 112, "trim")
for z in (105, 112):
    d.box(39, 1, z, 39, 4, z, "wood_beam")
d.box(39, 6, 107, 39, 8, 112, lambda x, y, z: "wood" if y == 6 else PANE)
d.box(34, 6, 107, 39, 8, 107, lambda x, y, z: "wood" if y == 6 or x == 34 else PANE)
d.box(34, 9, 107, 39, 9, 112, "wood")
d.box(36, 6, 107, 36, 7, 107, "air")
d.flight(35, 1, 101, "south", 5, 2)
d.box(39, 6, 105, 39, 6, 106, "wood_fence")
d.box(36, 6, 105, 39, 6, 105, "wood_fence")
counter(37, 110, 37, 111, 6, "west")
d.set(38, 6, 110, stairs("wood", "east"))
d.set(37, 7, 110, "white_carpet")
d.set(37, 7, 111, "white_candle[candles=2,lit=false]")
d.set(34, 6, 109, "loot:office[facing=east]")
d.box(34, 6, 110, 34, 7, 111, "chiseled_bookshelf[facing=east]")
d.set(36, 8, 109, LAMP)
for x, z in ((34, 109), (34, 110), (35, 112), (36, 112), (34, 112)):
    d.box(x, 1, z, x, 1 + (x + z) % 2, z, "barrel[facing=up]")

# ---- Between the hall and the low shops: a wall with three arches
d.box(HX1, 1, HZ1, HX1, 6, HZ2, "wall")
for z1, z2 in ((83, 86), (96, 99), (102, 104)):
    d.box(HX1, 1, z1, HX1, 4, z2, "air")
    d.box(HX1, 5, z1 - 1, HX1, 5, z2 + 1, "trim")
d.box(17, 1, HZ1 + 1, 17, 6, HZ2 - 1, "wall")
for z in range(HZ1 + 1, HZ2):                                        # Walls between shops go up into the roof
    for x in (17, HX1):
        for y in range(7, 12):
            if d.get(x, y, z) is None:
                below = d.get(x, y - 1, z)
                above = any(split(d.get(x, h, z) or "air")[0] in ("roof", "roof_slab") for h in range(y, 14))
                if above and below:
                    d.set(x, y, z, "wall")
for z1, z2 in ((85, 87), (99, 101)):
    d.box(17, 1, z1, 17, 3, z2, "air")
    d.box(17, 4, z1 - 1, 17, 4, z2 + 1, "trim")
d.box(4, 1, 96, 16, 6, 96, "wall")
d.box(4, 7, 96, 16, 10, 96, lambda x, y, z: d.get(x, y, z))
d.box(12, 1, 96, 14, 3, 96, "air")
d.box(11, 4, 96, 15, 4, 96, "trim")

# The machine shop: a line shaft under the roof, belts down to every machine
for x in (21, 28):
    d.box(x, 6, 82, x, 6, 111, "polished_basalt[axis=z]")
    for z in (81, 88, 96, 104, 112):
        d.box(x, 1 if z not in (81, 112) else 6, z, x, 5, z, "wood_beam") if z in (88, 96, 104) else d.set(x, 6, z, "accent")
machines = ["stonecutter[facing=east]", "smithing_table", "grindstone[face=floor,facing=east]", "blast_furnace[facing=east]", "fletching_table", "loom[facing=east]"]
for i, z in enumerate((83, 86, 91, 94, 99, 102, 107, 110)):
    for x, side in ((21, "east"), (28, "west")):
        d.set(x, 7, z, "iron_block")
        d.box(x, 2, z, x, 5, z, "iron_chain[axis=y]")
        kind = (i + x) % 4
        if kind == 0:                                                # A lathe
            d.box(x, 1, z - 1, x, 1, z + 1, stairs("polished_andesite", side, top=True))
            d.set(x, 2, z - 1, "iron_block")
            d.set(x, 2, z, "lightning_rod[facing=south]")
            d.set(x, 2, z + 1, "polished_andesite_slab[type=bottom]")
        elif kind == 1:                                              # A drill
            d.box(x, 1, z, x, 1, z, "iron_block")
            d.set(x, 2, z, "lightning_rod[facing=down]")
            d.set(x, 3, z, "waxed_copper_block")
            d.set(x, 1, z + 1, "polished_andesite_slab[type=top]")
        elif kind == 2:                                              # A press
            d.box(x, 1, z - 1, x, 3, z - 1, STEEL)
            d.box(x, 1, z + 1, x, 3, z + 1, STEEL)
            d.set(x, 3, z, "piston[facing=down,extended=false]")
            d.set(x, 1, z, "iron_block")
        else:                                                        # A saw
            d.box(x, 1, z - 1, x, 1, z + 1, "wood")
            d.set(x, 2, z, f"stonecutter[facing={side}]")
        d.set(x + (2 if side == "east" else -2), 1, z, stairs("wood", side)) if i % 3 == 0 else None
for z in (84, 90, 100, 108):
    d.set(32, 1, z, "barrel[facing=up]")
    d.set(18, 1, z + 1, "barrel[facing=up]")
d.box(18, 1, 94, 18, 3, 97, "barrel[facing=east]")
d.loot(18, 1, 92, "tools", "east")
for z in (84, 92, 100, 108):
    hang(25, z)

# The smithy: two hearths against the chimney, a steam hammer, water, coal
d.box(6, 1, 90, 6, 1, 94, "polished_andesite")
d.box(5, 1, 91, 5, 4, 93, "air")
d.box(5, 0, 91, 5, 0, 93, "blackstone")
d.box(5, 1, 91, 5, 1, 93, "campfire[lit=false,facing=east]")
d.box(6, 5, 90, 6, 5, 94, stairs("trim", "west", top=True))
d.clear(6, 1, 91, 6, 1, 93)
d.set(6, 1, 90, "cauldron")
d.set(6, 1, 94, "water_cauldron[level=3]")
d.box(10, 1, 90, 10, 1, 92, IRON)                                     # The hammer
d.set(10, 2, 91, "iron_block")
for z in (89, 93):
    d.box(10, 1, z, 10, 5, z, STEEL)
d.box(10, 5, 90, 10, 5, 92, STEEL)
d.box(10, 6, 91, 10, 8, 91, "polished_basalt[axis=y]")
d.set(10, 4, 91, "piston[facing=down,extended=false]")
for x, z in ((8, 87), (13, 90), (8, 84)):
    d.set(x, 1, z, "anvil[facing=east]")
    d.set(x + 1, 1, z, "wood_log[axis=y]")
d.box(4, 1, 82, 5, 1, 84, "coal_block")
d.set(4, 2, 83, "coal_block")
for i, z in enumerate((82, 84, 86, 88)):                              # Tools on the wall, rods in the corner
    d.set(16, 2, z, "tripwire_hook[facing=west]") if z not in (86,) else None
d.box(14, 1, 81, 16, 1, 81, "waxed_copper_grate")
d.box(8, 1, 81, 11, 3, 81, lambda x, y, z: "iron_bars" if y != 2 else "lightning_rod[facing=east]")   # Bar stock in its rack
counter(12, 86, 14, 86, 1, "north")
d.set(12, 2, 86, "grindstone[face=floor,facing=north]")
d.set(14, 2, 86, "iron_trapdoor[facing=north,half=bottom,open=false]")
d.box(7, 1, 88, 7, 2, 88, "brown_wool")                                # Bellows
d.set(7, 1, 89, "wood_fence")
d.box(12, 1, 93, 13, 1, 94, "water_cauldron[level=3]")
for i, x in enumerate((9, 11, 13, 15)):                               # Hooks and hammers along the wall
    d.set(x, 3, 95, "tripwire_hook[facing=north]")
    d.set(x, 1, 95, "waxed_exposed_copper" if i % 2 else "iron_block") if x < 12 else None
d.box(14, 1, 94, 16, 2, 94, "raw_iron_block")
hang(9, 86)
d.loot(16, 1, 92, "tools", "west")

# Paint and joinery: a coach half blue, half still bare wood
p = Pen(5, 0, 106)
chassis(p, 0, 9, "floor", IRON)
for u in range(10):
    skin = "blue_concrete" if u < 4 else "blue_terracotta" if u == 4 else "wood"
    for v in (-2, 2):
        p.box(u, 3, v, u, 5, v, skin)
        if u in (2, 3, 6):
            p.set(u, 4, v, PANE if u < 5 else "air")
    if u in (0, 9):
        p.box(u, 3, -1, u, 5, 1, skin)
    if u < 7:
        p.box(u, 6, -1, u, 6, 1, "white_wool" if u < 5 else "wood")
        p.both(u, 6, 2, u, 6, slab("wood"))
    else:
        p.set(u, 6, -2, log("wood_beam", "x"))
        p.set(u, 6, 2, log("wood_beam", "x"))
p.box(7, 3, -2, 8, 5, -2, "air")
p.box(7, 1, -3, 8, 1, -3, stairs("wood", "south"))
d.box(12, 1, 103, 12, 1, 103, stairs("wood", "south"))
d.set(6, 3, 105, stairs("wood", "west"))
d.set(8, 3, 107, "blue_shulker_box")
for x, colour in ((5, "blue"), (6, "yellow"), (7, "white"), (9, "red")):   # Pots of paint
    d.set(x, 1, 98, "cauldron")
    d.set(x, 2, 98, colour + "_carpet")
d.box(10, 1, 98, 10, 1, 98, "blue_wool")
counter(6, 111, 11, 111, 1, "north")
d.set(7, 2, 111, "stonecutter[facing=north]")
d.set(9, 2, 111, "lever[face=floor,facing=north]")
d.set(11, 2, 111, "blue_candle[candles=1,lit=false]")
d.box(13, 1, 111, 16, 2, 112, "wood_beam[axis=x]")
d.box(13, 3, 112, 16, 3, 112, "wood_log[axis=x]")
d.loot(4, 1, 100, "warehouse", "east")
d.box(16, 1, 104, 16, 3, 104, "wood_fence")
for y in (1, 2):                                                     # Staging along the coach, sheets under the paint
    d.box(5, y, 103, 7, y, 103, "scaffolding[distance=0,bottom=false]")
for x in range(4, 9):
    for z in range(101, 110):
        if d.get(x, 1, z) is None and (x * 3 + z) % 4:
            d.set(x, 1, z, "white_carpet" if (x + z) % 5 else "blue_carpet")
for i, z in enumerate((97, 98, 100)):                                 # Doors drying, a sign half lettered
    d.box(15, 1, z, 15, 2, z, ("red_concrete", "yellow_concrete", "blue_concrete")[i])
d.box(13, 1, 108, 14, 1, 109, "wood_slab[type=top]")
d.set(13, 2, 108, "gold_block")
d.set(14, 2, 109, "yellow_candle[candles=2,lit=false]")
d.set(12, 1, 104, stairs("wood", "north"))
hang(10, 101)

# ------------------------------------------------------------------------------------------------ The forgotten siding

p = Pen(4, 0, 76)                                                     # An old coach where a family lives, with a porch and a stove
chassis(p, 0, 11, "floor", "wood")
for u in range(12):
    for v in (-2, 2):
        p.box(u, 3, v, u, 5, v, "wood" if u % 4 else "wood_beam")
        if u in (1, 2, 9, 10):
            p.set(u, 4, v, PANE)
            p.set(u, 5, v, "wood")
    if u in (0, 11):
        p.box(u, 3, -1, u, 5, 1, "wood")
    p.box(u, 6, -1, u, 6, 1, "roof")
    p.both(u, 6, 2, u, 6, stairs("roof", "south"))
p.box(5, 3, -2, 6, 4, -2, "air")
p.set(5, 5, -2, "red_wool")
p.set(6, 5, -2, "white_wool")
p.box(5, 1, -3, 6, 1, -3, stairs("wood", "south"))
p.set(1, 3, -1, "red_bed[facing=west,part=head]")
p.set(2, 3, -1, "red_bed[facing=west,part=foot]")
p.set(1, 3, 1, "light_blue_bed[facing=west,part=head]")
p.set(2, 3, 1, "light_blue_bed[facing=west,part=foot]")
p.set(1, 3, 0, "bookshelf")
p.set(1, 4, 0, "potted_oxeye_daisy")
p.box(4, 3, 1, 6, 3, 1, "wood_slab[type=top]")
p.set(5, 4, 1, "cake[bites=2]")
p.set(9, 3, -1, "furnace[facing=south]")
p.box(9, 4, -1, 9, 8, -1, POST)
p.set(10, 3, -1, "loot:home[facing=south]")
p.set(10, 3, 1, "wood_fence")
p.set(10, 4, 1, "wood_pressure_plate")
p.set(9, 3, 1, stairs("wood", "west"))
p.set(5, 5, 0, LAMP)
for x in range(4, 15):
    if x % 3 and x != 10:
        d.set(x, 0, 73, "farmland[moisture=7]")
        d.set(x, 1, 73, ("carrots[age=7]", "wheat[age=7]", "potatoes[age=5]")[x % 3] if x < 11 else "beetroots[age=3]")
for x in (17, 22):                                                    # Washing
    d.box(x, 1, 74, x, 3, 74, "wood_fence")
d.box(18, 3, 74, 21, 3, 74, "iron_chain[axis=x]")
d.box(18, 2, 74, 18, 2, 74, "white_wool")
d.box(20, 1, 74, 20, 2, 74, "light_blue_wool")
for z0, u0, block, stair in ((76, 18, "waxed_exposed_cut_copper", "waxed_exposed_cut_copper"), (76, 25, "waxed_weathered_cut_copper", "waxed_weathered_cut_copper")):   # Boilers that will never steam again
    for x in range(u0, u0 + 6):
        for v, side in ((-1, "south"), (1, "north")):
            d.set(x, 1, z0 + v, stairs(stair, side, top=True))
            d.set(x, 2, z0 + v, block)
            d.set(x, 3, z0 + v, stairs(stair, side))
        d.set(x, 1, z0, block)
        d.set(x, 3, z0, block)
        d.set(x, 2, z0, block if x == u0 + 5 and u0 == 18 or x == u0 and u0 == 25 else None)
d.set(28, 4, 76, block)
for i in range(26):                                                  # Weeds and flowers among the sleepers
    x, z = d.random.randrange(1, 36), d.random.choice((73, 74, 75, 77, 78, 79))
    if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass" and z < 79:
        d.set(x, 1, z, d.random.choice(("short_grass", "fern", "short_grass", "oxeye_daisy", "dandelion", "bush")))
d.box(31, 1, 75, 31, 2, 77, "red_concrete")
for z in (74, 78):
    d.box(31, 1, z, 31, 3, z, log("wood_beam"))

# ------------------------------------------------------------------------------------------------ Offices, canteen and bunks

OX1, OZ1, OX2, OZ2 = 64, 88, 77, 108
d.box(OX1, 0, OZ1, OX2, 0, OZ2, "foundation")
d.walls(OX1, 1, OZ1, OX2, 10, OZ2, "wall")
d.walls(OX1, 1, OZ1, OX2, 1, OZ2, "foundation")
d.walls(OX1, 5, OZ1, OX2, 5, OZ2, "trim")
for level in (0, 5, 10):
    d.box(OX1 + 1, level, OZ1 + 1, OX2 - 1, level, OZ2 - 1, "floor" if level != 10 else "wood")
for x in (OX1, OX2):
    for z in (OZ1, 95, 101, OZ2):
        d.box(x, 1, z, x, 10, z, "accent")
for z in (OZ1, OZ2):
    for x in (OX1, 68, 73, OX2):
        d.box(x, 1, z, x, 10, z, "accent")
        d.box(x, 1, z + (1 if z == OZ2 else -1), x, 9, z + (1 if z == OZ2 else -1), "accent")
        d.set(x, 1, z + (1 if z == OZ2 else -1), "foundation")
d.hip_roof(OX1 - 1, OZ1 - 1, OX2 + 1, OZ2 + 1, 11)
for x in range(OX1 - 1, OX2 + 2):
    for z in range(OZ1 - 1, OZ2 + 2):
        if (x in (OX1 - 1, OX2 + 1) or z in (OZ1 - 1, OZ2 + 1)) and d.get(x, 10, z) is None:
            side = "south" if z == OZ1 - 1 else "north" if z == OZ2 + 1 else "east" if x == OX1 - 1 else "west"
            d.set(x, 10, z, stairs("trim", side, top=True))
d.box(75, 11, 91, 76, 20, 91, "wall")                                 # Chimney
d.box(75, 19, 91, 76, 19, 91, "trim")
d.box(75, 21, 91, 76, 21, 91, "trim_wall")
d.box(69, 17, 96, 72, 19, 99, "accent")                               # A turret with the shift bell
d.box(70, 18, 96, 71, 19, 99, "air")
d.box(69, 18, 97, 72, 19, 98, "air")
d.box(70, 17, 97, 71, 17, 98, "wood")
d.set(70, 19, 97, "bell[attachment=ceiling,facing=north]")
d.box(69, 20, 96, 72, 20, 99, "wood")
d.hip_roof(68, 95, 73, 100, 21)
for level in (0, 5):                                                 # Windows
    for z1, z2 in ((89, 94), (96, 100), (102, 107)):
        for x, out in ((OX1, -1), (OX2, 1)):
            if level == 0 and x == OX1 and z1 == 96:
                continue
            for a in (z1 + 1, z2 - 2 if z2 - z1 > 4 else z2 - 1):
                d.box(x, level + 2, a, x, level + 3, a + (z2 - z1 > 4), PANE)
                for w in range(1 + (z2 - z1 > 4)):
                    d.set(x + out, level + 1, a + w, slab("trim", top=True))
                    d.set(x, level + 4, a + w, "trim")
    for x1 in (65, 69, 74):
        wide = 2 if x1 == 65 else 3 if x1 == 69 else 2
        for z, out in ((OZ1, -1), (OZ2, 1)):
            d.box(x1 + (x1 != 69) * 0, level + 2, z, x1 + wide, level + 3, z, PANE)
            d.box(x1, level + 1, z + out, x1 + wide, level + 1, z + out, slab("trim", top=True))
            d.box(x1, level + 4, z, x1 + wide, level + 4, z, "trim")
# The way in, from the court, under a balcony for the man who called the shifts
d.box(OX1, 1, 97, OX1, 3, 99, "air")
doors(OX1, 98, 0, "east", open=True)
d.set(OX1, 1, 97, "trim")
d.box(OX1, 2, 97, OX1, 3, 97, PANE)
d.set(OX1, 1, 99, "trim")
d.box(OX1, 2, 99, OX1, 3, 99, PANE)
d.set(OX1, 3, 98, "trim")
d.box(OX1 - 2, 5, 96, OX1 - 1, 5, 100, "trim")
d.box(OX1 - 2, 6, 96, OX1 - 2, 6, 100, "trim_wall")
d.set(OX1 - 1, 6, 96, "trim_wall")
d.set(OX1 - 1, 6, 100, "trim_wall")
for z in (96, 100):
    d.box(OX1 - 2, 1, z, OX1 - 2, 4, z, "trim_wall")
doors(OX1, 98, 5, "west", open=True)

# Inside: a stair hall in the middle
for level in (0, 5):
    d.box(65, level + 1, 95, 76, level + 4, 95, WHITE)
    d.box(65, level + 1, 101, 76, level + 4, 101, WHITE)
d.flight(71, 1, 99, "east", 5, 2)
d.box(70, 6, 98, 74, 6, 98, "wood_fence")
d.box(70, 6, 98, 70, 6, 100, "wood_fence")
lining(65, 96, 76, 100, 0, 4, WHITE, "green_terracotta")
lining(65, 96, 76, 100, 5, 4, WHITE, "green_terracotta")
d.box(70, 1, 96, 71, 1, 96, stairs("wood", "north"))
d.box(72, 2, 96, 75, 3, 96, BLACK)                                    # The roster: a row of pegs, few of them taken
for x in (72, 74, 75):
    d.set(x, 2, 97, "stone_button[face=wall,facing=south]")
d.set(73, 3, 97, "stone_button[face=wall,facing=south]")
d.set(68, 4, 98, LAMP)
d.set(68, 9, 98, LAMP)
doors(68, 101, 0, "south", 2, open=True)
doors(68, 95, 0, "north")
doors(67, 101, 5, "south")
doors(67, 95, 5, "north")
# The attic belongs to the yard's brass band: drums, horns, music, and the bell that called the shifts
for y in range(6, 11):
    d.set(66, y, 100, "ladder[facing=north]")
for x, z, what in ((68, 104, "note_block"), (70, 105, "note_block"), (72, 104, "note_block"), (67, 97, "barrel[facing=up]"), (73, 101, "jukebox"), (69, 91, "decorated_pot[facing=south]"), (74, 95, "red_shulker_box")):
    d.set(x, 11, z, what)
for x in (68, 70, 72):
    d.set(x, 11, 106, stairs("wood", "south"))
d.set(70, 11, 102, "lectern[facing=south]")
d.box(66, 11, 92, 67, 11, 92, "waxed_cut_copper")
d.set(67, 12, 92, "bell[attachment=floor,facing=south]")
d.loot(74, 11, 99, "treasure", "west")
# The canteen
tiles(65, 102, 76, 107, 0, "red_terracotta", WHITE)
lining(65, 102, 76, 107, 0, 4, "white_terracotta", "red_terracotta")
counter(74, 102, 74, 106, 1, "west")
d.box(76, 1, 103, 76, 1, 104, "smoker[facing=west]")
d.set(76, 1, 105, "water_cauldron[level=2]")
d.loot(76, 1, 107, "kitchen", "west")
d.set(74, 2, 103, "decorated_pot[facing=west]")
d.set(74, 2, 105, "bell[attachment=floor,facing=west]")
for x in (66, 70):
    for z in (104, 106):
        d.box(x, 1, z, x + 2, 1, z, slab("wood", top=True))
        d.set(x + 1, 2, z, "white_candle[candles=1,lit=false]" if (x + z) % 4 else None)
    d.box(x, 1, 105, x + 2, 1, 105, stairs("wood", "north"))
    d.box(x, 1, 107, x + 2, 1, 107, stairs("wood", "south"))
d.set(70, 4, 104, LAMP)
# Washroom and lockers
tiles(65, 89, 76, 94, 0, WHITE, "light_blue_terracotta")
lining(65, 89, 76, 94, 0, 4, WHITE, "light_blue_terracotta")
for z in (90, 92):
    d.box(75, 1, z, 76, 3, z, WHITE)
for z in (89, 91, 93):                                                # Showers
    d.set(76, 3, z, "tripwire_hook[facing=west]")
    d.set(76, 0, z, "iron_block")
d.box(65, 1, 89, 65, 2, 93, "barrel[facing=east]")
d.box(69, 1, 91, 72, 1, 91, stairs("wood", "north"))
d.box(69, 1, 92, 72, 1, 92, stairs("wood", "south"))
for x in (70, 71, 72):
    d.set(x, 1, 89, "water_cauldron[level=1]")
d.set(70, 4, 92, LAMP)
# Upstairs: the traffic office with its map of the yard, and the bunks
lining(65, 102, 76, 107, 5, 4, "yellow_terracotta", "wood")
d.box(69, 7, 101, 75, 9, 101, BLACK)
MAP = ("lllllll", "gkykgkr", "kggkkyk")
for row, line in enumerate(MAP):
    for a, dot in enumerate(line):
        d.set(75 - a, 9 - row, 102, {"l": "lime_terracotta", "g": GREY, "k": BLACK, "y": "yellow_concrete", "r": "red_concrete"}[dot])
counter(69, 105, 74, 105, 6, "north")
for x, what in ((69, "white_carpet"), (70, "lever[face=floor,facing=north]"), (72, "white_candle[candles=3,lit=false]"), (74, "note_block")):
    d.set(x, 7, 105, what)
d.set(71, 6, 106, stairs("wood", "south"))
d.set(73, 6, 106, stairs("wood", "south"))
d.box(76, 6, 104, 76, 7, 107, "chiseled_bookshelf[facing=west]")
d.loot(65, 6, 107, "office", "east")
d.set(71, 9, 104, LAMP)
lining(65, 89, 76, 94, 5, 4, "light_blue_terracotta", WHITE)
for i, x in enumerate((66, 69, 72, 75)):
    d.bed(x, 6, 90, "north", ("gray", "white", "gray", "brown")[i])
    if x < 75:
        d.set(x + 1, 6, 89, "barrel[facing=up]")
        d.set(x + 1, 7, 89, ("white_candle[candles=1,lit=false]", "potted_fern", "red_candle[candles=2,lit=false]")[i])
table(73, 6, 93)
d.set(74, 6, 93, stairs("wood", "east"))
d.set(72, 6, 93, stairs("wood", "west"))
d.set(76, 6, 94, "loot:home[facing=north]")
d.set(70, 9, 92, LAMP)

# ------------------------------------------------------------------------------------------------ The court, the gate and the first engine

d.box(50, 0, 80, 63, 0, 117, "paving_2")
for x in range(50, 64):
    for z in range(80, 118):
        if (x - 50) % 4 and (z - 80) % 4:
            d.set(x, 0, z, "cobbles")
# The plinth and its engine: a tub on wheels with a chimney like a factory
d.box(54, 0, 93, 61, 0, 104, "grass")
d.box(55, 1, 94, 60, 1, 103, "trim")
d.walls(54, 1, 93, 61, 1, 104, slab("trim"))
p = Pen(57, 1, 103, 3)
for v in (-1, 1):
    wheel(p, 6, v, "red_nether_brick", "red_nether_bricks")
    for u in (1, 3):
        p.set(u, 1, v, BASALT)
p.box(0, 2, -1, 7, 2, 1, "wood")
p.box(0, 2, 0, 0, 2, 0, "red_concrete")
for u in range(1, 7):
    hoop = u in (1, 4, 6)
    p.box(u, 3, -1, u, 4, 1, "waxed_cut_copper" if hoop else "wood_beam[axis=x]")
    p.set(u, 5, 0, "waxed_cut_copper" if hoop else "wood_beam[axis=x]")
    for v, side in ((-1, "south"), (1, "north")):
        p.set(u, 5, v, stairs("waxed_cut_copper" if hoop else "wood", side))
p.box(1, 6, 0, 1, 11, 0, "polished_basalt[axis=y]")
p.set(1, 12, 0, "hopper[facing=down]")
p.set(5, 6, 0, "waxed_copper_block")
p.box(7, 3, -1, 8, 3, 1, "wood")
p.box(8, 4, -1, 8, 4, 1, "iron_bars")
p.both(2, 4, 2, 5, 4, "lightning_rod[facing=east]")
for x, z in ((54, 93), (61, 93), (54, 104), (61, 104)):
    d.set(x, 1, z, "trim")
    d.set(x, 2, z, "trim_wall")
    d.set(x, 3, z, LAMP)

for x in (56, 65):                                                   # The gate
    d.box(x - 1, 1, 115, x, 8, 116, "accent")
    d.box(x - 1, 1, 115, x, 1, 116, "foundation")
    d.box(x - 1, 6, 115, x, 6, 116, "trim")
    d.box(x - 1, 9, 115, x, 9, 116, "trim")
    d.box(x - 1, 10, 115, x, 10, 116, LAMP)
    d.box(x - 1, 11, 115, x, 11, 116, slab("trim"))
for x in range(57, 64):
    lift = 1 if abs(x - 60) <= 1 else 0
    d.set(x, 8 + lift, 116, "trim")
    d.set(x, 8 + lift, 115, "trim")
    d.set(x, 7, 116, "iron_bars")
for x in range(56, 65):                                              # A wheel over it
    for y in range(9, 18):
        a, b = abs(x - 60), abs(y - 13)
        far = math.hypot(a, b)
        if 2.6 < far < 3.7 or a == b and far < 2.6:
            d.set(x, y, 116, "trim")
            if far > 2.6:
                d.set(x, y, 115, "trim")
d.box(59, 9, 115, 61, 9, 116, "trim")
for x, side in ((57, -1), (63, 1)):                                   # Iron leaves, folded back
    d.box(x, 1, 112, x, 4, 114, "iron_bars")


def boundary(x1, z1, x2, z2, height=2):
    """The yard's wall, with a pier every six blocks."""
    long = max(abs(x2 - x1), abs(z2 - z1))
    for i in range(long + 1):
        x = x1 + (x2 > x1) * i
        z = z1 + (z2 > z1) * i
        if d.get(x, 1, z) is not None:
            continue
        pier = i % 6 == 0 or i == long
        d.set(x, 1, z, "foundation")
        d.box(x, 2, z, x, height + pier, z, "accent" if pier else "wall")
        d.set(x, height + 1 + pier, z, slab("trim"))


boundary(51, 116, 54, 116)
boundary(66, 116, 80, 116)
boundary(97, 116, 118, 116)
boundary(118, 78, 118, 116)
boundary(1, 1, 1, 79)
boundary(1, 1, 79, 1)
boundary(96, 1, 118, 1)
boundary(118, 1, 118, 27)

# The gatekeeper
d.walls(50, 1, 108, 53, 4, 112, "wall")
d.walls(50, 1, 108, 53, 1, 112, "foundation")
d.box(51, 0, 109, 52, 0, 111, "floor")
d.box(53, 2, 109, 53, 3, 111, PANE)
d.box(51, 2, 112, 52, 3, 112, PANE)
doors(52, 108, 0, "south", open=True)
d.hip_roof(49, 107, 54, 113, 5)
d.set(52, 1, 111, stairs("wood", "west", top=True))
d.set(51, 1, 111, stairs("wood", "west"))
d.set(52, 2, 111, "white_carpet")
d.set(51, 1, 109, "barrel[facing=up]")
d.set(55, 1, 111, "foundation")
d.set(55, 2, 111, "trim_wall")
for i in range(5):
    d.set(55, 3 + i, 111 - i // 3, "red_concrete" if i % 2 else WHITE)

# Level crossing where the main track leaves the yard
for z in (117,):
    for x, hinge in ((80, 0), (88, 0)):
        d.box(x, 1, z, x, 3, z, "accent")
        d.set(x, 4, z, LAMP)
for i in range(5):
    d.set(80, 2, 116 - i, "red_concrete" if i % 2 else WHITE)
    d.set(88, 2, 116 - i, "red_concrete" if i % 2 else WHITE)
for x in (80, 88):
    d.box(x, 1, 112, x, 1, 112, "trim_wall")
    d.set(x, 1, 116, "trim_wall")

# ------------------------------------------------------------------------------------------------ The signal box

BX1, BZ1, BX2, BZ2 = 90, 104, 95, 114
d.box(BX1, 0, BZ1, BX2, 0, BZ2, "paving")
d.walls(BX1, 1, BZ1, BX2, 6, BZ2, "wall")
d.walls(BX1, 1, BZ1, BX2, 1, BZ2, "foundation")
for x in (BX1, BX2):
    for z in (BZ1, 109, BZ2):
        d.box(x, 1, z, x, 6, z, "accent")
d.box(BX1 - 1, 6, BZ1 - 1, BX2 + 1, 6, BZ2 + 1, "wood")
d.box(BX1, 6, BZ1, BX2, 6, BZ2, "floor")
for x in range(BX1 - 1, BX2 + 2):
    for z in range(BZ1 - 1, BZ2 + 2):
        edge = x in (BX1 - 1, BX2 + 1) or z in (BZ1 - 1, BZ2 + 1)
        wall = x in (BX1, BX2) or z in (BZ1, BZ2)
        if edge:
            side = "south" if z == BZ1 - 1 else "north" if z == BZ2 + 1 else "east" if x == BX1 - 1 else "west"
            d.set(x, 5, z, stairs("trim", side, top=True)) if BX1 <= x <= BX2 and BZ1 <= z <= BZ2 or (x + z) % 3 == 0 else None
            d.set(x, 7, z, "iron_bars")
        elif wall:
            corner = x in (BX1, BX2) and z in (BZ1, 109, BZ2)
            d.set(x, 7, z, "wood")
            d.box(x, 8, z, x, 10, z, "wood_beam" if corner else PANE)
            d.box(x, 11, z, x, 14, z, "trim" if (x + z) % 4 else "accent")
d.box(BX1 + 1, 12, BZ1 + 1, BX2 - 1, 14, BZ2 - 1, "wood")
d.box(BX1 + 1, 11, BZ1 + 1, BX2 - 1, 11, BZ2 - 1, "wood")
d.hip_roof(BX1 - 2, BZ1 - 2, BX2 + 2, BZ2 + 2, 12)
d.box(94, 13, 106, 94, 18, 106, "wall")
d.set(94, 19, 106, "trim_wall")
for x1, x2 in ((91, 94),):
    d.box(BX1, 3, 106, BX1, 4, 107, PANE)
    d.box(BX1, 3, 111, BX1, 4, 112, PANE)
    d.box(BX2, 3, 111, BX2, 4, 112, PANE)
    d.box(92, 3, BZ2, 93, 4, BZ2, PANE)
doors(BX2, 107, 0, "west", open=True)
for i in range(6):                                                   # Stairs on the garden side
    d.set(97, 1 + i, 113 - i, stairs("wood", "north"))
    d.set(98, 1 + i, 113 - i, stairs("wood", "north"))
    if i:
        d.set(97, i, 113 - i, stairs("wood", "south", top=True))
        d.set(98, i, 113 - i, stairs("wood", "south", top=True))
    d.set(99, 2 + i, 113 - i, "wood_fence")
    d.set(99, 1 + i, 113 - i, "wood")
d.box(97, 6, 105, 98, 6, 107, "wood")
d.box(99, 6, 105, 99, 6, 107, "wood")
d.box(99, 7, 105, 99, 7, 107, "wood_fence")
d.box(97, 7, 104, 99, 7, 104, "wood_fence")
d.box(97, 6, 104, 99, 6, 104, "wood")
for x in (97, 99):
    d.box(x, 1, 104, x, 5, 104, "wood_fence")
d.clear(96, 7, 105, 96, 7, 107)
doors(BX2, 106, 6, "west", open=True)
d.set(BX2, 9, 106, "trim")
# Levers in a row, a shelf of bells and a diagram over them, the stove, the armchair
d.box(91, 7, 107, 91, 7, 113, stairs("polished_andesite", "east", top=True))
for z in range(107, 114):
    d.set(91, 8, z, "lever[face=floor,facing=" + ("east" if z % 3 else "west") + "]")
d.box(91, 10, 107, 91, 10, 113, lambda x, y, z: "bell[attachment=ceiling,facing=east]" if z in (108, 111) else BLACK if z % 2 else "yellow_terracotta")
d.set(94, 7, 105, "furnace[facing=west]")
d.box(94, 8, 105, 94, 10, 105, POST)
d.set(94, 11, 105, "wood")
d.set(94, 7, 112, stairs("wood", "south"))
d.set(94, 7, 111, "red_carpet")
d.set(93, 7, 113, "wood_fence")
d.set(93, 8, 113, "white_candle[candles=2,lit=false]")
d.loot(91, 7, 105, "office", "south")
d.set(92, 10, 110, LAMP)
d.box(91, 1, 105, 91, 3, 113, lambda x, y, z: "iron_bars" if z % 2 else "iron_chain[axis=y]")   # Below: rods and relays
d.box(94, 1, 109, 94, 3, 113, "waxed_copper_grate")
d.set(94, 2, 111, "redstone_lamp")
d.loot(93, 1, 113, "tools", "north")
d.set(93, 4, 109, LAMP)

# ------------------------------------------------------------------------------------------------ The allotments behind it

d.box(101, 0, 88, 101, 0, 115, "dirt_path")
d.box(96, 0, 103, 101, 0, 103, "dirt_path")
d.box(96, 0, 115, 101, 0, 115, "dirt_path")
d.box(99, 0, 108, 99, 0, 114, "dirt_path")
for i, (x1, z1, x2, z2, crop) in enumerate(((103, 105, 107, 107, "wheat[age=7]"), (103, 109, 107, 110, "carrots[age=7]"), (103, 112, 107, 114, "potatoes[age=7]"), (110, 105, 115, 106, "beetroots[age=3]"), (110, 108, 115, 110, "wheat[age=6]"), (110, 112, 113, 114, "melon"))):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, 0, z, "farmland[moisture=7]" if crop != "melon" else "coarse_dirt")
            if crop == "melon":
                d.set(x, 1, z, ("pumpkin", None, "melon", None, "short_grass")[(x * 2 + z) % 5])
            elif (x * 5 + z * 3) % 9:
                d.set(x, 1, z, crop)
d.box(108, 1, 104, 108, 1, 114, "wood_fence")
d.set(108, 1, 111, "wood_fence_gate[facing=east,open=true]")
d.set(105, 1, 108, "wood_fence")                                      # A scarecrow in a signalman's hat
d.set(105, 2, 108, "hay_block[axis=y]")
d.set(104, 2, 108, "wood_fence")
d.set(106, 2, 108, "wood_fence")
d.set(105, 3, 108, "carved_pumpkin[facing=south]")
d.set(105, 4, 108, "black_carpet")
d.set(103, 1, 104, "composter")
d.set(116, 1, 112, "beehive[facing=west]")
d.set(116, 1, 109, "beehive[facing=west]")
# A van without wheels makes a good hut
p = Pen(105, -1, 98)
for u in range(8):
    for v in (-2, 2):
        p.box(u, 2, v, u, 5, v, "wood_beam" if u in (0, 3, 7) else "red_terracotta")
    if u in (0, 7):
        p.box(u, 2, -1, u, 5, 1, "red_terracotta")
    p.box(u, 1, -1, u, 1, 1, "floor")
    p.box(u, 6, -1, u, 6, 1, "roof")
    p.both(u, 6, 2, u, 6, stairs("roof", "south"))
p.box(4, 2, 2, 5, 3, 2, "air")
p.set(2, 4, 2, PANE)
p.set(1, 4, 2, PANE)
p.set(6, 2, -1, "loot:tools[facing=west]")
p.set(1, 2, -1, "gray_bed[facing=west,part=head]")
p.set(2, 2, -1, "gray_bed[facing=west,part=foot]")
p.set(1, 2, 1, "barrel[facing=up]")
p.set(1, 3, 1, "white_candle[candles=3,lit=false]")
p.set(3, 5, 0, LAMP)
p.set(6, 2, 1, "composter")
bench(109, 101, 111, 101, 1, "south")
# Four small mounds under the tree
d.tree(113, 1, 92, height=6, radius=3)
for i, x in enumerate((106, 108, 110, 116)):
    d.box(x, 0, 88, x, 0, 89, "coarse_dirt")
    d.set(x, 1, 87, "wood_fence")
    d.set(x, 1, 88, ("poppy", "white_tulip", "poppy", "cornflower")[i])
for x, z, h in ((104, 91, 4), (6, 7, 5), (116, 82, 5), (3, 68, 4)):
    d.tree(x, 1, z, height=h)
for x, z in ((8, 12), (4, 11), (11, 5)):
    d.set(x, 1, z, "bush")
p = Pen(9, 0, 8)
wheel(p, 0, 0, "polished_deepslate", STEEL)
for i in range(70):                                                  # Tall grass in every corner nobody mows
    x, z = d.random.randrange(2, 118), d.random.randrange(2, 116)
    if d.get(x, 1, z) is None and d.get(x, 0, z) == "grass":
        d.set(x, 1, z, d.random.choice(("short_grass", "fern", "short_grass", "oxeye_daisy")))

# A lorry, loaded for a journey, and the drums that closed the road to everybody else
d.box(62, 1, 61, 70, 1, 61, IRON)
for x in (63, 67, 69):
    for z in (60, 62):
        d.set(x, 1, z, BASALT)
d.box(62, 2, 60, 64, 3, 62, "green_concrete")
d.set(63, 2, 61, stairs("dark_oak", "east"))
d.box(63, 3, 60, 63, 3, 62, "air")
d.box(62, 3, 60, 62, 3, 62, "black_stained_glass")
d.box(62, 4, 60, 64, 4, 62, "smooth_stone_slab[type=bottom]")
d.box(61, 1, 60, 61, 1, 62, "iron_block")
d.set(61, 2, 60, LAMP)
d.set(61, 2, 62, LAMP)
d.set(61, 2, 61, "green_concrete")
d.box(65, 2, 60, 70, 2, 62, "wood")
for x in range(65, 71):
    for z in (60, 62):
        d.set(x, 3, z, "wood_fence")
for x, what in ((65, "brown_shulker_box"), (66, "white_wool"), (67, "red_shulker_box"), (68, "bookshelf"), (69, "barrel[facing=up]")):
    d.set(x, 3, 61, what)
d.set(66, 4, 61, "light_blue_wool")
d.set(68, 4, 61, "potted_fern")
for x, z in ((50, 54), (52, 55), (54, 56), (56, 57)):
    d.set(x + 2, 1, z + 2, "barrel[facing=up]")
    d.set(x + 2, 2, z + 2, "red_carpet" if x % 4 else "white_carpet")

# Lamps, heaps and stacks where the ground would be bare
for x, z, arm in ((52, 82, "east"), (62, 86, "west"), (80, 80, "east"), (80, 62, None), (47, 58, "west"), (63, 56, "west"), (80, 96, "east"), (96, 90, "west"), (36, 72, "east")):
    lamp_post(x, z, arm=arm)
d.box(66, 1, 72, 73, 1, 74, "wood_log[axis=x]")                       # Sleepers, rails, and a spare set of points
d.box(66, 2, 72, 73, 2, 73, "wood_log[axis=x]")
d.box(67, 3, 72, 72, 3, 72, "wood_log[axis=x]")
for z in (77, 78, 80):
    d.box(66, 1, z, 75, 1, z, "polished_andesite_slab[type=bottom]")
d.box(68, 1, 83, 71, 1, 85, "wood_slab[type=top]")
d.box(69, 2, 83, 70, 2, 85, "barrel[facing=up]")
for i in range(3):
    p = Pen(75, 0, 66 + i * 3)
    for v in (-1, 1):
        wheel(p, 0, v, "polished_deepslate", STEEL) if i != 1 else None
    p.set(0, 2, 0, BASALT) if i != 1 else None

d.save()
