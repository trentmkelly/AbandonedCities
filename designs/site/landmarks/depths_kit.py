"""Shared by what lies below the pit: mine_sump, stone_arch, drill_rig and drill_head. Metals, pipes, rock, and two checks of our own."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import NOT_FULL, ORDER, SIDES, neighbours, opposite, slab, split, stairs

ORANGE, BLACK = "orange_concrete", "black_concrete"
PALE, GREY, WHITE = "light_gray_concrete", "gray_concrete", "white_concrete"
STEEL, DARK = "polished_deepslate", "deepslate_tiles"
LAMP = "redstone_lamp"
BARS = "iron_bars"
CHAIN = "iron_chain[axis=y]"
TUBE = "polished_basalt"
COPPER, CUT = "waxed_copper_block", "waxed_cut_copper"
RUST, OLD = "waxed_exposed_copper", "waxed_weathered_copper"
GRATE = "waxed_copper_grate"


def noise(x, y, z, seed=0):
    """The same number between 0 and 1 for the same place, every time."""
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65536


def lumps(x, y, z, scale=3.0, seed=0):
    """Noise that changes slowly from block to block."""
    x, y, z = x / scale, y / scale, z / scale
    a, b, c = math.floor(x), math.floor(y), math.floor(z)
    u, v, w = ((t - f) ** 2 * (3 - 2 * (t - f)) for t, f in ((x, a), (y, b), (z, c)))
    total = 0
    for i, p in ((0, 1 - u), (1, u)):
        for j, q in ((0, 1 - v), (1, v)):
            for k, r in ((0, 1 - w), (1, w)):
                total += p * q * r * noise(a + i, b + j, c + k, seed)
    return total


def pick(table, n):
    """An entry of ((share, block), ...) for a number between 0 and 1."""
    for share, block in table:
        if n < share:
            return block
        n -= share
    return table[-1][1]


def hazard(x, y, z):
    """Slanting bands of orange and black."""
    return ORANGE if (x + y + z) // 2 % 2 else BLACK


def disc(d, cx, y, cz, inner, outer, block):
    """One layer of a ring: every block whose middle lies between these distances. `block` may take x, y, z."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer and 0 <= x < d.size and 0 <= z < d.size:
                d.set(x, y, z, block)


def tube(d, points, radius, block, inner=-1, flange=None, every=6):
    """A round pipe along straight pieces that run along the axes. `inner` leaves it hollow, `flange` is the block of its collars."""
    for (x1, y1, z1), (x2, y2, z2) in zip(points, points[1:]):
        axis = "x" if x1 != x2 else "y" if y1 != y2 else "z"
        length = abs(x2 - x1) + abs(y2 - y1) + abs(z2 - z1)
        reach = math.ceil(radius) + 1
        for i in range(length + 1):
            t = i / max(1, length)
            at = (round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t), round(z1 + (z2 - z1) * t))
            collar = flange and i % every == every // 2
            for a in range(-reach, reach + 1):
                for b in range(-reach, reach + 1):
                    r = math.hypot(a, b)
                    if inner < r <= radius + (1 if collar else 0):
                        x, y, z = {"x": (0, a, b), "y": (a, 0, b), "z": (a, b, 0)}[axis]
                        put = flange if collar else block
                        d.set(at[0] + x, at[1] + y, at[2] + z, f"{put}[axis={axis}]" if put in (TUBE, "basalt") else put)


def line_rock(d, rock, below=0, lowest=-48):
    """Rock behind every space that was dug, so that no cave of the real world opens into it. Leaves the ends of tunnels open, and
    whatever lies below the layer `lowest`."""
    new = {}
    for at, block in d.blocks.items():
        if at[1] > below or not NOT_FULL.search(split(block)[0]):
            continue
        for x, y, z in neighbours(at):
            if (x, y, z) not in d.blocks and lowest <= y <= 0 and 0 <= x < d.size and 0 <= z < d.size:
                new[x, y, z] = rock(x, y, z)
    d.blocks.update(new)


def sign(d, side, plane, a, y, r=3):
    """The sign of the mine on a wall: a hollow diamond on its tip, orange with a black edge."""
    for i in range(-r - 1, r + 2):
        for j in range(-r - 1, r + 2):
            far = abs(i) + abs(j)
            if r - 1 <= far <= r + 1:
                block = ORANGE if far == r else BLACK
                d.set(*((plane, y + j, a + i) if SIDES[side][0] else (a + i, y + j, plane)), block)


def leaks(d):
    """Places where water would run into the dry: beside or below it."""
    found = [at for at, block in d.blocks.items() if block == "air" and at[1] <= 0 and any(d.is_wet(beside) for beside in neighbours(at)[:5] if beside in d.blocks)]
    if found:
        print(f"WARNING: water runs into {len(found)} dry places, such as {sorted(found)[:6]}")
    dry = [at for at, block in d.blocks.items() if block == "water" and (at[0], at[1] - 1, at[2]) in d.blocks and d.blocks[at[0], at[1] - 1, at[2]] == "air"]
    if dry:
        print(f"WARNING: water hangs over air at {dry[:6]}")


def explore(d, starts, name="here"):
    """Walks through a design that hangs in the air, which the usual check does not do. Starts are where feet are."""
    from check import Walker
    walker = Walker(d)
    d_front = [(x, y * 2 + half, z) for x, y, z in starts for half in (0, 1, -1) if walker.stands(x, y * 2 + half, z)]
    if not d_front:
        print(f"WARNING: nobody can stand at {starts}")
        return set()
    reached = walker.walk(d_front)
    print(f"Walking from {name} reaches {len(reached)} places, on layers {min(r[1] for r in reached) / 2 - 1:g} to {max(r[1] for r in reached) / 2 - 1:g}")
    shut = [at for at, block in d.blocks.items() if block.startswith("loot:") and not any((at[0] + a, at[1] * 2 + b, at[2] + c) in reached for a in range(-2, 3) for b in range(-3, 4) for c in range(-2, 3))]
    if shut:
        print(f"WARNING: chests out of reach: {shut}")
    return reached
