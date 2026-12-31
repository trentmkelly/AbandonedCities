"""Shapes and furniture that the homes of the first and second age in this folder share. Draws nothing itself.

Finish with `finish(d, name=(x, y, z), ...)` instead of `d.save()`: it also finds water that would run out, things that hang from
nothing, chests that cannot open and named places that nobody can reach.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for folder in (("..", "..", "hidden", "landmarks"), ("..", "..", "monuments"), ("..", "..")):
    sys.path.insert(0, os.path.join(HERE, *folder))
import numpy as np

import sculpt
from cosy import arch, books, disc, fill, flap, left, lint, pot, rect, right, rim, round_window, rug, shelf, step
from kit import NOT_FULL, ORDER, SIDES, Design, log, opposite, slab, split, stairs

SEA = "light_blue_stained_glass"
FINE = 4
# What the edges of a smooth surface are cut from
EDGES = {"wall": "smooth_quartz", "accent": "smooth_quartz", "roof": "roof", "trim": "trim", "foundation": "trim", "grass": "trim"}


class Clay:
    def __init__(self, size):
        self.size, self.blocks = size, {}

    def set(self, x, y, z, block):
        self.blocks[x, y, z] = block

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))


def smooth(d, shape, low, high, paint, bias=0.5):
    """Carves a shape, a function of arrays x, y, z that is negative inside, with stairs and slabs along its edges. The block x, y, z
    fills the space from x to x + 1. `paint` names the block for each place, or None to leave it out."""
    clay = Clay(d.size)
    sculpt.carve(clay, [(shape, "clay")], low, high, bias=bias)
    for (x, y, z), block in clay.blocks.items():
        material = paint(x, y, z) if callable(paint) else paint
        if material:
            d.set(x, y, z, material if block == "clay" else block.replace("clay", EDGES.get(material, "smooth_quartz")))
    return set(clay.blocks)


def cells(size, shape, low, high):
    """The blocks that lie for more than half inside a shape."""
    at = (np.arange(size * FINE) + .5) / FINE
    tall = high - low + 1
    up = low + (np.arange(tall * FINE) + .5) / FINE
    x, y, z = np.meshgrid(at, up, at, indexing="ij")
    share = (shape(x, y, z) <= 0).astype(float).reshape(size, FINE, tall, FINE, size, FINE).mean(axis=(1, 3, 5))
    return {(int(a), int(b) + low, int(c)) for a, b, c in np.argwhere(share > .5)}


def hollow(body, bottom=1):
    """The blocks of a set that have it on every side. Below its lowest layer lies the ground."""
    return {(x, y, z) for x, y, z in body if all(at in body for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)))
            and (y == bottom or (x, y - 1, z) in body)}


# ---- Furniture for people of our size. `facing` is the side somebody looks towards

def seat(d, x, y, z, facing, material="wood"):
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(d, x, y, z, top=None, material="wood"):
    d.set(x, y, z, slab(material, top=True))
    if top:
        d.set(x, y + 1, z, top)


def bed(d, x, y, z, facing, colour, pillow="white", board=None, length=2):
    """No real bed: wool with a pillow of carpet. x, y, z is its foot, the head lies towards `facing`."""
    for i in range(length):
        a, b = step(x, z, facing, i)
        d.set(a, y, b, f"{colour}_wool" if i < length - 1 else f"{pillow}_wool")
        if i < length - 1:
            d.set(a, y + 1, b, f"{colour}_carpet")
    if board:
        a, b = step(x, z, facing, length)
        d.set(a, y, b, board)


def candles(n=3, colour=""):
    """Burnt down long ago."""
    return f"{colour + '_' if colour else ''}candle[candles={n},lit=false]"


def banner(d, x, y, z, facing, colour):
    d.set(x, y, z, f"{colour}_wall_banner[facing={facing}]")


def chain(d, x, y1, y2, z):
    d.box(x, y1, z, x, y2, z, "iron_chain[axis=y]")


def winding(d, x, y, z, rise, start=0, material="trim", way=1):
    """A stair that winds up in a shaft of two by two whose lowest corner is x, z."""
    for i in range(rise):
        n = (start + i * way) % 4
        a, b = ((0, 0), (1, 0), (1, 1), (0, 1))[n]
        d.set(x + a, y + i, z + b, stairs(material, ORDER[n] if way > 0 else ORDER[(n + 3) % 4]))


def chorus(d, x, y, z, height, branches=(), pot=False):
    """A chorus plant whose lowest block is x, y, z. It ends in a flower or, because the game drops a stem that has branches and goes on above
    them, in branches towards these sides with a flower on each. With `pot`, end stone lies below it."""
    if pot:
        d.set(x, y - 1, z, "end_stone")
    top = y + height - 1
    plants = {(x, up, z) for up in range(y, top + 1)} | {(*step(x, z, side)[:1], top, step(x, z, side)[1]) for side in branches}
    flowers = {(a, top + 1, c) for a, b, c in plants if b == top and ((a, c) != (x, z) or not branches)}
    for a, b, c in plants:
        joined = {side: (a + e, b, c + f) in plants for side, (e, f) in SIDES.items()}
        joined["up"] = (a, b + 1, c) in plants | flowers
        joined["down"] = (a, b - 1, c) in plants or (a, c) == (x, z)
        d.set(a, b, c, "chorus_plant[" + ",".join(f"{side}={str(yes).lower()}" for side, yes in joined.items()) + "]")
    for at in flowers:
        d.set(*at, "chorus_flower[age=5]")


def box_of(d, x, y, z, colour, facing="up"):
    d.set(x, y, z, f"{colour + '_' if colour else ''}shulker_box[facing={facing}]")


def finish(d, **spots):
    d.blocks = {at: block for at, block in d.blocks.items() if block is not None}
    for each in lint(d, spots):
        print("LOOK:", each)
    d.save()


def pierce(d, x, y, z, side, glass=SEA):
    """A pane in the wall that somebody at x, y, z looks at, and nothing in front of it."""
    a, b = step(x, z, side)
    while d.get(a, y, b) is None:
        a, b = step(a, b, side)
        if not (0 <= a < d.size and 0 <= b < d.size):
            raise ValueError(f"no wall {side} of {(x, y, z)}")
    d.set(a, y, b, glass)
    while 0 <= (at := step(a, b, side))[0] < d.size and 0 <= at[1] < d.size:
        a, b = at
        d.clear(a, y, b, a, y, b)


def climb(d, x, y, z, facing, rise, roof=99, **more):
    """A flight like d.flight that leaves everything from layer `roof` up as it is."""
    kept = {at: block for at, block in d.blocks.items() if at[1] >= roof}
    d.flight(x, y, z, facing, rise, **more)
    d.blocks.update(kept)


def eye(d, x, y, z, side, glass=SEA):
    """A window like a cross with thick arms: three by three without its corners, which looks round from the street. x, y, z is its middle."""
    a, b = SIDES[right(side)]
    for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        d.set(x + a * i, y + j, z + b * i, glass)


# ---- Furniture for those who came after, a head taller

def high_seat(d, x, y, z, facing, block="wood", back="wood"):
    """A stool one block high with a back, for somebody who looks towards `facing`."""
    d.set(x, y, z, block)
    flap(d, x, y + 1, z, facing, back)


def high_table(d, x, y, z, top=None, leg="wood_fence", material="wood"):
    """Its top is two blocks above the floor."""
    if leg:
        d.set(x, y, z, leg)
    d.set(x, y + 1, z, slab(material, top=True))
    if top:
        d.set(x, y + 2, z, top)


def vessel(d, x, y, z, facing="south", lid="wood"):
    """Water, with a lid on it."""
    d.set(x, y, z, "water_cauldron[level=3]")
    flap(d, x, y + 1, z, facing, lid, open=False)


def horns(d, x1, y, z1, x2, z2, material="roof", tip="end_rod[facing=up]", tall=2, run=2, skip=()):
    """The corners of a roof, turned up, but for those that are skipped."""
    for x, sx in ((x1, 1), (x2, -1)):
        for z, sz in ((z1, 1), (z2, -1)):
            if (x, z) in skip:
                continue
            d.box(x, y, z, x, y + tall - 1, z, material)
            if tip:
                d.set(x, y + tall, z, tip)
            for i in range(1, run + 1):
                low = i == run
                d.set(x + sx * i, y, z, slab(material) if low else stairs(material, "west" if sx > 0 else "east"))
                d.set(x, y, z + sz * i, slab(material) if low else stairs(material, "north" if sz > 0 else "south"))
