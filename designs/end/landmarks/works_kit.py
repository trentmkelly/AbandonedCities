"""What the archive tower and the bridge works share: walls that are drawn once and turned to four sides, eaves whose corners turn up, and books."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, SIDES, log, opposite, slab, split, stairs

LEFT = {"south": "west", "west": "north", "north": "east", "east": "south"}      # towards lower `along`
RIGHT = {side: opposite(other) for side, other in LEFT.items()}
# Which of the six books stand in a shelf
FILLED = ["111111", "110111", "111010", "011011", "100100", "001000", "000000"]


class Frame:
    """Draws on one side of a square tower around cx, cz. `along` runs from left to right as seen from outside, `out` away from the middle."""

    def __init__(self, d, cx, cz, side):
        self.d, self.cx, self.cz, self.side = d, cx, cz, side
        self.left, self.right, self.back = LEFT[side], RIGHT[side], opposite(side)

    def at(self, along, out):
        ox, oz = SIDES[self.side]
        rx, rz = SIDES[self.right]
        return self.cx + ox * out + rx * along, self.cz + oz * out + rz * along

    def set(self, along, y, out, block):
        x, z = self.at(along, out)
        self.d.set(x, y, z, block)

    def get(self, along, y, out):
        x, z = self.at(along, out)
        return self.d.get(x, y, z)

    def box(self, a1, y1, o1, a2, y2, o2, block):
        (x1, z1), (x2, z2) = self.at(a1, o1), self.at(a2, o2)
        self.d.box(x1, y1, z1, x2, y2, z2, block)

    def clear(self, a1, y1, o1, a2, y2, o2):
        (x1, z1), (x2, z2) = self.at(a1, o1), self.at(a2, o2)
        self.d.clear(x1, y1, z1, x2, y2, z2)


def frames(d, cx, cz):
    return [Frame(d, cx, cz, side) for side in ("south", "west", "north", "east")]


def eave(d, cx, cz, half, y, lift=2, tip="end_rod[facing=up]", block="roof"):
    """The edge of a storey: bevelled below, and its corners turn up towards the sky."""
    for f in frames(d, cx, cz):
        for a in range(-half, half + 1):
            f.set(a, y, half, stairs(block, f.back, top=True))
        for e, side in ((1, f.right), (-1, f.left)):
            f.set(e * (half - 2), y + 1, half, slab(block))
            f.set(e * (half - 1), y + 1, half, stairs(block, side))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + sx * half, cz + sz * half
            for up in range(1, lift + 1):
                d.set(x, y + up, z, block)
            if tip:
                d.set(x, y + lift + 1, z, tip)


def books(d, facing, full=.7):
    """A shelf with some of its six books left."""
    n = d.random.random()
    pattern = d.random.choice(FILLED[:2]) if n < full else d.random.choice(FILLED[2:])
    return f"chiseled_bookshelf[facing={facing}," + ",".join(f"slot_{i}_occupied={'true' if c == '1' else 'false'}" for i, c in enumerate(pattern)) + "]"


def link(d, middle, u, v, half, block, thick=.6, radius=1.45):
    """One link of a great chain. `u` is the way the chain runs and `v` the way the link lies flat."""
    reach = int(half + radius + 2)
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    for dx in range(-reach, reach + 1):
        for dy in range(-reach, reach + 1):
            for dz in range(-reach, reach + 1):
                at = (round(middle[0]) + dx, round(middle[1]) + dy, round(middle[2]) + dz)
                off = [at[i] - middle[i] for i in range(3)]
                a, b, c = (sum(off[i] * w[i] for i in range(3)) for w in (u, v, n))
                over = max(0, abs(a) - half)
                if math.hypot(math.hypot(over, b) - radius, c) <= thick and d.get(*at) is None:
                    d.set(*at, block)


def great_chain(d, path, block="roof", other="trim", half=1.5, pitch=4.9, side=(1, 0, 0)):
    """A chain of stone links along `path`, a function from 0..1 to a point. Every second link stands on its edge."""
    points = [path(i / 400) for i in range(401)]
    walked, lengths = 0, [0]
    for p, q in zip(points, points[1:]):
        walked += math.dist(p, q)
        lengths.append(walked)
    count = max(1, round(walked / pitch))
    for k in range(count):
        target = walked * (k + .5) / count
        i = min(range(401), key=lambda i: abs(lengths[i] - target))
        p, q = points[max(0, i - 3)], points[min(400, i + 3)]
        length = math.dist(p, q)
        u = tuple((q[j] - p[j]) / length for j in range(3))
        flat = (u[1] * side[2] - u[2] * side[1], u[2] * side[0] - u[0] * side[2], u[0] * side[1] - u[1] * side[0])
        link(d, points[i], u, flat if k % 2 == 0 else side, half, block if k % 2 == 0 else other)
