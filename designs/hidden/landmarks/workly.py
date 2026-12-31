"""Shapes and small things that the workshops in this folder share. Draws nothing itself."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
from kit import ORDER, SIDES, Design, log, opposite, slab, stairs

BULB = "waxed_copper_bulb[lit=true]"
LANTERN = "lantern[hanging=true]"
LEAVES = "azalea_leaves[persistent=true]"
BLOOM = "flowering_azalea_leaves[persistent=true]"


# ---- Outlines: sets of (x, z)

def disc(cx, cz, r):
    return {(x, z) for x in range(-2, 24) for z in range(-2, 24) if math.hypot(x - cx, z - cz) <= r + .01}


def rounded(x1, z1, x2, z2, r):
    """A rectangle with round corners."""
    cells = set()
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            dx = max(x1 + r - x, x - (x2 - r), 0)
            dz = max(z1 + r - z, z - (z2 - r), 0)
            if math.hypot(dx, dz) <= r + .3:
                cells.add((x, z))
    return cells


def beside(x, z):
    return [(x + dx, z + dz) for dx, dz in SIDES.values()]


def rim(cells):
    """Its outermost blocks."""
    return {at for at in cells if any(b not in cells for b in beside(*at))}


def inner(cells):
    return cells - rim(cells)


def fill(d, cells, y1, y2, block):
    for y in range(y1, y2 + 1):
        for x, z in cells:
            d.set(x, y, z, block)


def skirt(d, cells, y, material="trim", top=False, only=None):
    """Stairs all around the outside: a sloping foot, or with `top` a cornice."""
    around = {b for at in cells for b in beside(*at)} - cells
    corners = {(x + a, z + b) for x, z in cells for a in (-1, 1) for b in (-1, 1)} - cells - around
    for x, z in around | corners:
        if not (0 <= x < d.size and 0 <= z < d.size) or d.get(x, y, z) is not None or only and not only(x, z):
            continue
        side = next((s for s, (dx, dz) in SIDES.items() if (x + dx, z + dz) in cells), None)
        if side is None:
            side = next(s for s, (dx, dz) in SIDES.items() if s in ("east", "west") and any((x + dx, z + e) in cells for e in (-1, 1)))
        d.set(x, y, z, stairs(material, side, top))


# ---- Round things in a wall. `along` is the direction in which the wall runs, x or z

def spot(x, y, z, along, by, up):
    return (x + by, y + up, z) if along == "x" else (x, y + up, z + by)


def low_side(along):
    return ("west", "east") if along == "x" else ("north", "south")


def round_hole(d, x, y, z, along, half=1, tall=3, fill=None, material="trim", foot=False):
    """An opening `half` blocks to each side of its middle, round at the top, and at the bottom too unless `foot`. x, y, z is the
    middle of its lowest row. `fill` is glass, or None for a way through."""
    a, b = low_side(along)
    for up in range(tall):
        for by in range(-half, half + 1):
            at = spot(x, y, z, along, by, up)
            corner = abs(by) == half and (up == tall - 1 or up == 0 and not foot)
            if corner:
                d.set(*at, stairs(material, a if by < 0 else b, top=up > 0))
            elif fill:
                d.set(*at, fill)
            else:
                d.clear(*at, *at)


def rolling_stone(d, x, y, z, along, material="polished_tuff", eye="chiseled_tuff_bricks"):
    """A door of stone, three blocks across, standing on its edge."""
    a, b = low_side(along)
    for up in range(3):
        for by in (-1, 0, 1):
            corner = by and up != 1
            d.set(*spot(x, y, z, along, by, up), stairs(material, b if by < 0 else a, top=up == 0) if corner else eye if by == 0 and up == 1 else material)


def fern(d, x, y1, z, y2, shaft="wood_beam[axis=y]", leaf="trim", foot=True, sides=ORDER):
    """A column that opens like a fern at the top."""
    d.box(x, y1, z, x, y2, z, shaft)
    for side in sides:
        dx, dz = SIDES[side]
        if d.get(x + dx, y2, z + dz) is None:
            d.set(x + dx, y2, z + dz, stairs(leaf, opposite(side), top=True))
        if foot and d.get(x + dx, y1, z + dz) is None:
            d.set(x + dx, y1, z + dz, stairs(leaf, opposite(side)))


# ---- Green

def hang(d, x, y, z, length, berries=(0,)):
    """Glow berries hanging down from layer y, as far as there is room."""
    if not (0 <= x < d.size and 0 <= z < d.size):
        return
    free = 0
    while free < length and d.get(x, y - free, z) is None and y - free >= 1:
        free += 1
    for i in range(free):
        name = "cave_vines" if i == free - 1 else "cave_vines_plant"
        d.set(x, y - i, z, f"{name}[berries={'true' if i % 3 in berries else 'false'}]")


def put(d, x, y, z, block):
    """Only where nothing is yet."""
    if 0 <= x < d.size and 0 <= z < d.size and d.get(x, y, z) is None:
        d.set(x, y, z, block)


def lamp(d, x, z, height=3):
    """A lamp post like those along the streets."""
    d.set(x, 1, z, "trim_wall")
    for y in range(2, height):
        d.set(x, y, z, "trim_wall")
    d.set(x, height, z, BULB)
    d.set(x, height + 1, z, slab("roof"))


def seat(d, x, y, z, facing, material="wood"):
    """Whoever sits here looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(d, x, y, z, material="wood"):
    d.set(x, y, z, material + "_slab[type=top]")


def button(kind, facing="north"):
    return f"{kind}_button[face=floor,facing={facing}]"


def ground(d, paint):
    for x in range(d.size):
        for z in range(d.size):
            block = paint(x, z)
            if block:
                d.set(x, 0, z, block)


def shaft(d, x, z, low, facing, top=0):
    """A ladder from layer `low` up to a hatch on layer `top`. `facing` is the way its rungs look."""
    d.box(x, low, z, x, top - 1, z, f"ladder[facing={facing}]")
    d.set(x, top, z, f"wood_trapdoor[facing={opposite(facing)},half=bottom,open=true]")


# ---- Domes

def lathe(d, cx, cz, profile, low, high, whole="roof", edge=None, thick=1.0, bias=0.5):
    """A round shell smoothed with stairs and slabs. `profile` is a list of (height, radius); cx, cz are block numbers. Clears the inside."""
    import numpy as np
    import sculpt
    heights, radii = [h for h, _ in profile], [r for _, r in profile]
    mx, mz = cx + .5, cz + .5

    class Clay:
        size, blocks = d.size, {}

        def set(self, x, y, z, block):
            self.blocks[x, y, z] = block
    clay = Clay()
    clay.blocks = {}

    def solid(x, y, z):
        return np.maximum(np.hypot(x - mx, z - mz) - np.interp(y, heights, radii), np.maximum(low - y, y - heights[-1]))
    sculpt.carve(clay, [(solid, "clay")], low, high, bias=bias)
    for (x, y, z), block in clay.blocks.items():
        if math.hypot(x - cx, z - cz) <= np.interp(y + 1.0, heights, radii) - thick - .5 and y + 1 < heights[-1]:
            d.clear(x, y, z, x, y, z)
            continue
        paint = whole(x, y, z) if callable(whole) else whole
        d.set(x, y, z, paint if block == "clay" else block.replace("clay", edge or paint))


def cellar(d, cells, low, high, wall="foundation", floor="cobbles"):
    """Digs a room under the ground: air on layers low to high, a floor below it and a wall around it, corners too. Dig the next room
    after this one and then the way between them."""
    around = {(x + a, z + b) for x, z in cells for a in (-1, 0, 1) for b in (-1, 0, 1)} - cells
    for x, z in cells:
        d.set(x, low - 1, z, floor)
        d.box(x, low, z, x, high, z, "air")
    for x, z in around:
        for y in range(low, high + 1):
            put(d, x, y, z, wall)


def climb(d, x, y, z, facing, rise, width=1, material="wood", under="foundation"):
    """Like Design.flight, but underground too, where whatever is not drawn would be earth."""
    d.flight(x, y, z, facing, rise, width, material, under)
    dx, dz = SIDES[facing]
    wx, wz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
    for w in range(width):
        for i in range(rise):
            for up in range(1, 5):
                if y + i + up <= 0:
                    put(d, x + dx * i + wx * w, y + i + up, z + dz * i + wz * w, "air")


def pendant(d, x, y, z, light=BULB):
    """A lamp on a chain that goes up to whatever is above."""
    d.set(x, y, z, light)
    for up in range(y + 1, y + 8):
        if d.get(x, up, z) is not None:
            return
        d.set(x, up, z, "waxed_copper_chain[axis=y]")
