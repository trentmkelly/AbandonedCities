"""Parts of the village that the lake took. Nobody lives here, nothing burns here, and nothing that water would carry off. Saves nothing.

The people knew the day. They took the doors, the windows and the furniture, swept up, and left what was part of the walls."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_kit import *
from kit import Design, ORDER, split

WASHED = re.compile(r"torch$|_carpet$|_button$|_plate$|^lever$|^flower_pot$|^potted_|^redstone|_sapling$|^cobweb$|^fern$|_bush$|_head$|^leaf_litter$|rail$|_grass$|^(dandelion|poppy|cornflower)$")
TURF = "coarse_dirt"


def village(id, name, size, type=None):
    d = Design(id, name, size=size, world="site", type=type)
    d.box(0, 0, 0, size - 1, 0, size - 1, lambda x, y, z: TURF if d.random.random() < 0.75 else "mud" if d.random.random() < 0.7 else "dirt")
    return d


def finish(d):
    wet = sorted({split(block)[0] for block in d.blocks.values() if WASHED.search(split(block)[0])})
    if wet:
        raise SystemExit(f"Water would wash away {wet}")
    d.save()


def opening(d, side, plane, a1, a2, y1, y2, shutters=True, sill=True, lintel="wood_beam"):
    """A window without its glass: a hole with a sill, a beam above, and shutters folded back."""
    put = face(d, side, plane)
    low, high = ends(side)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "air")
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
        put(a, y2 + 1, 0, f"{lintel}[axis={'z' if SIDES[side][0] else 'x'}]")
    if shutters:
        for a in (a1 - 1, a2 + 1):
            for y in range(y1, y2 + 1):
                put(a, y, 1, shutter(side))


def doorway(d, side, plane, a1, a2, height=3, step=True):
    put = face(d, side, plane)
    for a in range(a1, a2 + 1):
        for y in range(1, height + 1):
            put(a, y, 0, "air")
        put(a, 0, 0, "trim")
        if step:
            put(a, 0, 1, "trim")
    for a in (a1 - 1, a2 + 1):
        for y in range(1, height + 1):
            put(a, y, 0, "wood_beam[axis=y]")
    for a in range(a1 - 1, a2 + 2):
        put(a, height + 1, 0, f"wood_beam[axis={'z' if SIDES[side][0] else 'x'}]")


def stones(d, x1, y1, z1, x2, y2, z2):
    """Rough corners, as long and short stones."""
    for y in range(y1, y2 + 1):
        for x, dx in ((x1, 1), (x2, -1)):
            for z, dz in ((z1, 1), (z2, -1)):
                d.set(x, y, z, "trim")
                if y % 2:
                    d.set(x + dx, y, z, "trim")
                else:
                    d.set(x, y, z + dz, "trim")


def chimney(d, x1, z1, x2, z2, top):
    d.box(x1, 1, z1, x2, top, z2, "foundation")
    d.walls(x1, top, z1, x2, top, z2, "trim")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d.set(x, top + 1, z, slab("trim"))


def garden_wall(d, cells):
    for x, z in cells:
        d.set(x, 1, z, "cobbles" if (x * 7 + z * 5) % 11 < 4 else "cobbles_slab[type=bottom]")


def stump(d, x, z):
    """Every tree below the line was cut in the last winter."""
    d.set(x, 1, z, "wood_log[axis=y]")
    for dx, dz in SIDES.values():
        if d.random.random() < 0.5 and d.get(x + dx, 1, z + dz) is None:
            d.set(x + dx, 0, z + dz, "rooted_dirt")


def shell(d, x1, z1, x2, z2, high, floor="floor", corners=True):
    """Floor, walls and emptiness of a small house. The roof starts on layer `high` + 1."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.box(x1 + 1, 0, z1 + 1, x2 - 1, 0, z2 - 1, floor)
    d.walls(x1, 1, z1, x2, high, z2, lambda x, y, z: "foundation" if y == 1 else "wall")
    if corners:
        stones(d, x1, 1, z1, x2, high, z2)


def beams(d, x1, x2, y, z1, z2, step=2):
    """A wooden ceiling, its joists showing from below."""
    d.box(x1, y, z1, x2, y, z2, "wood")
    for x in range(x1, x2 + 1, step):
        d.box(x, y, z1, x, y, z2, "wood_beam[axis=z]")


def bedding(d, x1, z1, x2, z2, along="x"):
    """A kitchen garden, dug over one last time."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            row = z if along == "x" else x
            d.set(x, 0, z, "dirt" if row % 2 else "mud")


def well(d, x, z):
    d.walls(x - 1, 1, z - 1, x + 1, 1, z + 1, "trim")
    d.walls(x - 1, 0, z - 1, x + 1, 0, z + 1, "foundation")
    d.box(x, -4, z, x, 0, z, "air")
    d.box(x, -5, z, x, -5, z, "gravel")
    for a, c in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.box(x + a, -4, z + c, x + a, -1, z + c, "foundation")
    d.set(x, 1, z, "air")
    for a in (-1, 1):
        d.box(x + a, 2, z, x + a, 3, z, "wood_fence")
    d.box(x - 1, 4, z, x + 1, 4, z, "wood_beam[axis=x]")
