"""Shared by orchard_below, lantern_house, cells and chorus_basin: chorus that would really stand, and round and eight-sided walls. Not a design."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit import NOT_FULL, SIDES, ORDER, join, log, opposite, slab, split, stairs

FLOWER = "chorus_flower[age=5]"


def facing_out(dx, dz):
    """The side of the plot this place lies on, seen from the middle."""
    if abs(dx) > abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


def oct(dx, dz, cut=.72):
    """How far out a place lies, on an eight-sided plan. cut .707 is a regular one."""
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * cut)


def disc(size, radius, inner=-1, measure=math.hypot):
    c = size // 2
    return [(x, z) for x in range(size) for z in range(size) if inner < measure(x - c, z - c) <= radius]


def rim(cells):
    """Those cells that have a neighbour, also at a corner, outside. Closed for whoever walks, without steps that need corners."""
    cells = set(cells)
    return {(x, z) for x, z in cells if any((x + a, z + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)}


def edge(cells):
    """Those cells that have a side open to the outside."""
    cells = set(cells)
    return {(x, z) for x, z in cells if any((x + a, z + b) not in cells for a, b in SIDES.values())}


def fill(d, cells, y1, y2, block):
    for x, z in cells:
        d.box(x, y1, z, x, y2, z, block)


def chorus(d, x, y, z, tall, **arms):
    """A chorus tree on end stone at layer y - 1: a stem this many blocks tall, forking at its top. Each arm is named after its side, and is either 0, a
    flower right there, or (tall, {more arms}), a stem of its own that starts beside the last block of this one. Without arms it ends in a flower."""
    if not (0 <= x < d.size and 0 <= z < d.size):
        return
    if tall == 0:
        d.set(x, y, z, FLOWER)
        return
    for up in range(tall):
        d.set(x, y + up, z, "chorus_plant")
    if not arms:
        d.set(x, y + tall, z, FLOWER)
    for side, arm in arms.items():
        dx, dz = SIDES[side]
        height, more = (arm, {}) if isinstance(arm, int) else arm
        chorus(d, x + dx, y + tall - 1, z + dz, height, **more)


def join_chorus(d):
    """Joins up all chorus, and says which of it the game would drop."""
    near = {**{side: (a, 0, b) for side, (a, b) in SIDES.items()}, "up": (0, 1, 0), "down": (0, -1, 0)}
    get = lambda x, y, z: split(d.get(x, y, z) or "air")[0]
    for (x, y, z), block in list(d.blocks.items()):
        name = split(block)[0]
        below, above = get(x, y - 1, z), get(x, y + 1, z)
        beside = [(x + a, y, z + b) for a, b in SIDES.values()]
        plants = [at for at in beside if get(*at) == "chorus_plant"]
        if name == "chorus_plant":
            state = {}
            for side, (a, b, c) in near.items():
                other = get(x + a, y + b, z + c)
                state[side] = str(other in ("chorus_plant", "chorus_flower") or side == "down" and other == "end_stone").lower()
            d.set(x, y, z, join(name, state))
            held = below in ("chorus_plant", "end_stone") or any(get(a, b - 1, c) in ("chorus_plant", "end_stone") for a, b, c in plants)
            if not held or plants and above != "air" and below != "air":
                print("CHORUS: a plant would break at", (x, y, z))
        elif name == "chorus_flower":
            if below not in ("chorus_plant", "end_stone") and not (below == "air" and len(plants) == 1 and sum(get(*at) != "air" for at in beside) == 1):
                print("CHORUS: a flower would break at", (x, y, z), below, [get(*at) for at in beside])


def upturned(d, cells, y, material="trim", tip=True):
    """An eave around these cells, upside-down stairs, whose corners turn up."""
    cells = set(cells)
    for x, z in edge(cells):
        out = [side for side, (a, b) in SIDES.items() if (x + a, z + b) not in cells]
        d.set(x, y, z, stairs(material, opposite(out[0]), top=True))
        if tip and len(out) > 1:
            d.set(x, y, z, material)
            d.set(x, y + 1, z, slab(material))


def stair_house(d, top, floors, wall="wall", height=3, wide=0, lining=None):
    """The wall around the winding stairs, with a way through on the south side of every floor. Then the stairs."""
    c = d.size // 2
    d.walls(c - 3, 0, c - 3, c + 3, top, c + 3, wall)
    for y in floors:
        high = height[y] if isinstance(height, dict) else height
        d.clear(c - wide, y + 1, c + 3, c + wide, y + high, c + 3)
    d.stairwell(top)
