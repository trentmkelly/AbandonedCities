"""Shapes and furniture that the houses in this folder share. Draws nothing itself.

Positions in shapes are in blocks, and the block x, y, z fills the space from x to x + 1, as in sculpt.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "monuments"))
import numpy as np

import sculpt
from kit import ORDER, SIDES, opposite, slab, stairs

FINE = 4
GLOW = "pearlescent_froglight"
COPPER = "waxed_copper_block"


def filled(size, shape, low, high):
    """Which blocks lie for more than half inside a shape: a set of positions."""
    at = (np.arange(size * FINE) + 0.5) / FINE
    tall = high - low + 1
    up = low + (np.arange(tall * FINE) + 0.5) / FINE
    x, y, z = np.meshgrid(at, up, at, indexing="ij")
    share = (shape(x, y, z) <= 0).astype(float).reshape(size, FINE, tall, FINE, size, FINE).mean(axis=(1, 3, 5))
    return {(int(a), int(b) + low, int(c)) for a, b, c in np.argwhere(share > 0.5)}


class Clay:
    """Something to carve in before the paint goes on."""

    def __init__(self, size):
        self.size, self.blocks = size, {}

    def set(self, x, y, z, block):
        self.blocks[x, y, z] = block

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))


def smooth(d, shape, low, high, paint, bias=0.5):
    """Carves a shape with stairs and slabs along its edges. `paint` is a block for the whole ones, or a function of x, y, z; the
    edges are trim, or roof where the paint is. Returns the whole blocks."""
    clay = Clay(d.size)
    sculpt.carve(clay, [(shape, "clay")], low, high, bias=bias)
    whole = set()
    for (x, y, z), block in clay.blocks.items():
        material = paint(x, y, z) if callable(paint) else paint
        if material is None:
            continue
        if block == "clay":
            whole.add((x, y, z))
            d.set(x, y, z, material)
        else:
            d.set(x, y, z, block.replace("clay", "roof" if material == "roof" else "trim"))
    return whole


def rounded(d, shape, low, high, paint):
    """Carves a shape out of whole blocks, with slabs where only its upper or lower half is filled. Calmer than smooth()."""
    at = (np.arange(d.size * FINE) + 0.5) / FINE
    tall = high - low + 1
    up = low + (np.arange(tall * FINE) + 0.5) / FINE
    x, y, z = np.meshgrid(at, up, at, indexing="ij")
    share = (shape(x, y, z) <= 0).astype(float).reshape(d.size, FINE, tall * 2, FINE // 2, d.size, FINE).mean(axis=(1, 3, 5))
    for bx in range(d.size):
        for by in range(tall):
            for bz in range(d.size):
                lower, upper = share[bx, by * 2, bz] > 0.5, share[bx, by * 2 + 1, bz] > 0.5
                if lower or upper:
                    material = paint(bx, by + low, bz) if callable(paint) else paint
                    if material:
                        d.set(bx, by + low, bz, material if lower and upper else slab("roof" if material == "roof" else "trim", top=upper))


def seal(d, cells, block="wall"):
    """Makes whole blocks of the stairs and slabs around a room that has to hold air."""
    for x, y, z in cells:
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)):
            if at not in cells and (d.get(*at) or "_slab").split("[")[0].endswith(("_slab", "_stairs")):
                d.set(*at, block)


def thicken(d, cells, block="wall"):
    """The same from the inside, so that the outline keeps its stairs. Returns the cells that are left."""
    thin = {at for at in cells if any(b not in cells and (d.get(*b) or "").split("[")[0].endswith(("_slab", "_stairs"))
                                      for b in ((at[0] + 1, *at[1:]), (at[0] - 1, *at[1:]), (*at[:2], at[2] + 1), (*at[:2], at[2] - 1), (at[0], at[1] + 1, at[2])))}
    for at in thin:
        d.set(*at, block)
    return cells - thin


def ground(d, paint):
    """Paints layer 0. `paint` gets the distance from the middle too."""
    middle = (d.size - 1) / 2
    for x in range(d.size):
        for z in range(d.size):
            block = paint(x, z, float(np.hypot(x - middle, z - middle)))
            if block:
                d.set(x, 0, z, block)


# ---- Furniture. `facing` is the side somebody using it looks from or sits towards.

def step(x, z, side, by=1):
    return x + SIDES[side][0] * by, z + SIDES[side][1] * by


def right(side):
    return ORDER[(ORDER.index(side) + 1) % 4]


def seat(d, x, y, z, facing, material="waxed_cut_copper"):
    """A chair or part of a bench; whoever sits on it looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def crystal(d, x, y, z, foot="waxed_chiseled_copper", light=GLOW):
    """The lamp every house has: a light in a metal foot with a crystal growing from it. Three high."""
    d.set(x, y, z, foot)
    d.set(x, y + 1, z, light)
    d.set(x, y + 2, z, "amethyst_cluster[facing=up]")


def pendant(d, x, y, z, light=GLOW, chain=0):
    """A light under the ceiling at layer y, with a crystal below it."""
    for i in range(chain):
        d.set(x, y - i, z, "waxed_copper_chain[axis=y]")
    d.set(x, y - chain, z, light)
    d.set(x, y - chain - 1, z, "amethyst_cluster[facing=down]")


def shelf(d, x, y, z, facing, wood="warped"):
    d.set(x, y, z, f"{wood}_shelf[facing={facing}]")


def books(d, x, y, z, facing, some=(0, 1, 3, 4)):
    d.set(x, y, z, "chiseled_bookshelf[" + ",".join([f"facing={facing}"] + [f"slot_{i}_occupied={str(i in some).lower()}" for i in range(6)]) + "]")


def golem(d, x, y, z, facing, pose="sitting"):
    """A little man of copper: a toy, or help in the kitchen."""
    d.set(x, y, z, f"waxed_copper_golem_statue[copper_golem_pose={pose},facing={facing}]")


def winding(d, x, y, z, rise, start=0, material="trim"):
    """A stair that winds up in a shaft of two by two whose lowest corner is x, z. Leaves the rest of the shaft open."""
    for i in range(rise):
        n = (start + i) % 4
        a, b = ((0, 0), (1, 0), (1, 1), (0, 1))[n]
        d.set(x + a, y + i, z + b, stairs(material, ORDER[n]))


def flap(d, x, y, z, facing, material="waxed_copper", open=True, half="bottom"):
    d.set(x, y, z, f"{material}_trapdoor[facing={facing},half={half},open={str(open).lower()}]")


def leaves(kind):
    return f"{kind}_leaves[persistent=true]"
