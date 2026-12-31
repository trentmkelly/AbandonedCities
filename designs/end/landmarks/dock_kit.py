"""Shared by the harbour and the shipyard: smooth shapes in the stones of the End, roofs whose corners turn up, tusks and
rings below a deck, tall furniture. Draws nothing by itself."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
import numpy as np
import sculpt
from kit import ORDER, SIDES, opposite, slab, split, stairs

# Blocks whose stairs and slabs go by another name, or that borrow them from a neighbour in colour
SHAPES = {"purpur_block": "purpur", "bone_block": "smooth_quartz", "wood": "wood"}


def carve(d, parts, low, high, bias=0.5, keep=False, only_full=()):
    """sculpt.carve, with the right names for purpur and bone."""
    before = dict(d.blocks)
    sculpt.carve(d, parts, low, high, bias, keep, only_full)
    for at, block in d.blocks.items():
        if before.get(at) is block:
            continue
        for whole, base in SHAPES.items():
            for shape in ("_stairs", "_slab"):
                if block.startswith(whole + shape):
                    d.blocks[at] = base + block[len(whole):]


def upturned(d, x1, z1, x2, z2, y, height=None, corners="nsew", tip="end_rod[facing=up]", bed=True):
    """A hipped roof whose corners curl up. Returns its top layer."""
    top = d.hip_roof(x1, z1, x2, z2, y, "roof", height)
    size = d.size - 1
    for x, dx in ((x1, 1), (x2, -1)):
        for z, dz in ((z1, 1), (z2, -1)):
            d.set(x, y, z, "roof")
            d.set(x, y + 1, z, "roof")
            d.set(x, y + 2, z, tip)
            ns, ew = ("south" if dz < 0 else "north"), ("east" if dx < 0 else "west")
            d.set(x + dx, y, z, "roof")
            d.set(x, y, z + dz, "roof")
            d.set(x + dx, y + 1, z, stairs("roof", ew))
            d.set(x, y + 1, z + dz, stairs("roof", ns))
            d.set(x + 2 * dx, y + 1, z, slab("roof"))
            d.set(x, y + 1, z + 2 * dz, slab("roof"))
    return top


def disc(d, plane, at, u, v, radius, glass, frame="trim", bars=None):
    """A round window in the wall `plane` (x or z) = at, around u (along the wall) and v (up)."""
    for a in range(math.floor(u - radius - 1), math.ceil(u + radius + 1) + 1):
        for b in range(math.floor(v - radius - 1), math.ceil(v + radius + 1) + 1):
            r = math.hypot(a - u, b - v)
            if r <= radius + 1.1:
                block = frame if r > radius + .1 else glass(a - u, b - v) if callable(glass) else glass
                if block is None:
                    continue
                d.set(*((at, b, a) if plane == "x" else (a, b, at)), block)


def tusk(points, radii):
    return sculpt.curve(points, radii)


def winding(d, cx, cz, base, top, core="accent", step="trim"):
    """A narrow winding stair, three wide around one pillar, from the floor on layer `base` to the one on layer `top`: four layers a turn."""
    ring = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]
    for j in range((top - base) * 2 + 1):
        dx, dz = ring[j % 8]
        y = base + (j + 1) // 2
        for up in range(1, 4):
            if y + up <= top + 3 and (y + up, j) != (top, 0):
                d.blocks.pop((cx + dx, y + up, cz + dz), None)
        d.set(cx + dx, y, cz + dz, step if j % 2 == 0 else slab(step))
    d.box(cx, base, cz, cx, top + 1, cz, core)


def post(d, x, y, z, tall=3, stem="trim_wall"):
    """A lamp on a stem, under a small lid."""
    d.set(x, y, z, "trim")
    d.box(x, y + 1, z, x, y + tall - 1, z, stem)
    d.set(x, y + tall, z, "lamp")
    d.set(x, y + tall + 1, z, slab("roof"))


def bollard(d, x, y, z):
    d.set(x, y, z, "obsidian")
    d.set(x, y + 1, z, slab("trim"))


def chain(d, x1, y1, z1, x2, y2, z2, sag=0):
    """An iron chain between two places, stepping along x and z, with short drops where it sinks."""
    steps = max(abs(x2 - x1), abs(z2 - z1))
    last = None
    for i in range(steps + 1):
        t = i / max(1, steps)
        x, z = round(x1 + (x2 - x1) * t), round(z1 + (z2 - z1) * t)
        y = round(y1 + (y2 - y1) * t - sag * 4 * t * (1 - t))
        axis = "x" if abs(x2 - x1) >= abs(z2 - z1) else "z"
        spots = [(x, y, z, axis)]
        if last and last[1] != y:
            for k in range(min(last[1], y), max(last[1], y) + 1):
                spots.append((x, k, z, "y"))
        for a, b, c, axis in spots:
            if d.get(a, b, c) is None:
                d.set(a, b, c, f"iron_chain[axis={axis}]")
        last = (x, y, z)


def link_chain(d, x, z, top, count, block="obsidian"):
    """A great chain with links of stone, each five high, hanging from layer `top`. Returns the layer below it."""
    y = top
    for i in range(count):
        a, b = ((1, 0) if i % 2 else (0, 1))
        for up in range(5):
            if up in (0, 4):
                d.set(x, y - up, z, block)
            else:
                d.set(x + a, y - up, z + b, block)
                d.set(x - a, y - up, z - b, block)
        y -= 4
    return y
