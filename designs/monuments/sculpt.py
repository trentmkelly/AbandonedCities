"""Carves smooth shapes out of full blocks, slabs and stairs. Used by the statues in this folder; draws nothing itself.

Shapes are lists of (distance function, material). Positions are in blocks, and the block x, y, z fills the space from
x to x + 1, so the middle of a plot 13 wide is at 6.5. Every block is cut into eight corners, and the slab or stair
whose corners fit the shape best is placed there, which gives statues twice the detail that whole blocks have.
"""
import itertools
import math

import numpy as np

SIDES = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
ORDER = ["north", "east", "south", "west"]


def _patterns():
    """(block ending, corners filled) for everything that can be made of stairs and slabs. Corners are (x, y, z) halves."""
    every = list(itertools.product((0, 1), repeat=3))
    result = [("", {c: 1 for c in every})]
    for half, low in (("bottom", 0), ("top", 1)):
        base = {c for c in every if c[1] == low}
        result.append((f"_slab[type={half}]", {c: 1 for c in base}))
        for i, facing in enumerate(ORDER):
            fx, fz = SIDES[facing]
            rx, rz = SIDES[ORDER[(i + 1) % 4]]

            def is_at(c, dx, dz):
                return (c[0] * 2 - 1) * dx + (c[2] * 2 - 1) * dz > 0

            ahead = {c for c in every if c[1] != low and is_at(c, fx, fz)}
            behind = {c for c in every if c[1] != low and not is_at(c, fx, fz)}
            right = {c for c in every if is_at(c, rx, rz)}
            for shape, extra in (("straight", ahead), ("outer_right", ahead & right), ("outer_left", ahead - right),
                                 ("inner_right", ahead | behind & right), ("inner_left", ahead | behind - right)):
                result.append((f"_stairs[facing={facing},half={half},shape={shape}]", {c: 1 for c in base | extra}))
    return result


PATTERNS = _patterns()
CORNERS = list(itertools.product((0, 1), repeat=3))
MATRIX = np.array([[p.get(c, 0) for c in CORNERS] for _, p in PATTERNS], dtype=float)
FINE = 4  # samples along each side of a block


# ---- Shapes: functions of three arrays that are negative inside

def _v(p):
    return np.array(p, dtype=float)


def ball(centre, radius):
    c = _v(centre)
    return lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - radius


def frame(ahead, up=(0, 1, 0)):
    """Three directions at right angles: along `ahead`, as near to `up` as possible, and to the side."""
    a = _v(ahead) / np.linalg.norm(ahead)
    s = np.cross(a, _v(up))
    s /= np.linalg.norm(s)
    return a, np.cross(s, a), s


def _local(centre, axes):
    c = _v(centre)
    return lambda x, y, z: [(x - c[0]) * a[0] + (y - c[1]) * a[1] + (z - c[2]) * a[2] for a in axes]


STRAIGHT = (_v((1, 0, 0)), _v((0, 1, 0)), _v((0, 0, 1)))


def egg(centre, radii, axes=STRAIGHT):
    """An ellipsoid with these radii along the three axes."""
    local = _local(centre, axes)

    def field(x, y, z):
        u, v, w = local(x, y, z)
        k = np.sqrt((u / radii[0]) ** 2 + (v / radii[1]) ** 2 + (w / radii[2]) ** 2)
        return (k - 1) * min(radii)
    return field


def block(centre, radii, axes=STRAIGHT, round=0.0):
    """A box with these half sizes along the three axes."""
    local = _local(centre, axes)

    def field(x, y, z):
        q = [np.abs(p) - (r - round) for p, r in zip(local(x, y, z), radii)]
        out = np.sqrt(sum(np.maximum(p, 0) ** 2 for p in q))
        return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - round
    return field


def limb(a, b, ra, rb=None):
    """A rounded bar from a to b whose thickness goes from ra to rb."""
    a, b = _v(a), _v(b)
    rb = ra if rb is None else rb
    d = b - a
    length = max(float(d @ d), 1e-9)

    def field(x, y, z):
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / length, 0, 1)
        return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
    return field


def path(points, radii):
    """Limbs from point to point."""
    return union(*(limb(a, b, ra, rb) for a, b, ra, rb in zip(points, points[1:], radii, radii[1:])))


def curve(points, radii, steps=8):
    """Like path, but bent smoothly through all the points."""
    pts = [_v(p) for p in points]
    pts = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out, thick = [], []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            thick.append(radii[i - 1] + (radii[i] - radii[i - 1]) * t)
    out.append(pts[-2])
    thick.append(radii[-1])
    return path(out, thick)


def turned_on_lathe(centre, profile):
    """A round thing standing at centre: profile is a list of (height, radius)."""
    heights = [h for h, _ in profile]
    radii = [r for _, r in profile]

    def field(x, y, z):
        r = np.hypot(x - centre[0], z - centre[2])
        h = y - centre[1]
        return np.maximum(r - np.interp(h, heights, radii), np.maximum(heights[0] - h, h - heights[-1]))
    return field


def picture(rows, left, top, middle, thick, edge=0.5, slope=0.5, flip=False):
    """A side view drawn with # signs, one for each half block, given thickness along z: `edge` from the middle at its
    outline and `slope` more for every sign further in, up to `thick`. Its top left corner is at x = left, y = top."""
    width = max(map(len, rows))
    mask = np.array([[c != "." for c in row.ljust(width, ".")] for row in rows])
    if flip:
        mask = mask[:, ::-1]
    padded = np.pad(mask, 1)
    depth = np.zeros(padded.shape)
    left_over, level = padded.copy(), 0
    while left_over.any():
        depth[left_over] = level
        inner = left_over.copy()
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            inner &= np.roll(left_over, by, axis)
        left_over, level = inner, level + 1
    half = np.where(padded, np.minimum(edge + slope * depth, thick), -1.0)

    def field(x, y, z):
        i = np.clip(np.floor((top - y) * 2).astype(int) + 1, 0, padded.shape[0] - 1)
        j = np.clip(np.floor((x - left) * 2).astype(int) + 1, 0, padded.shape[1] - 1)
        return np.abs(z - middle) - half[i, j]
    return field


def ring(centre, radius, thick, axes=STRAIGHT, wide=None):
    """A hoop around the second axis. `thick` is half its thickness outwards, `wide` half its width along that axis."""
    local = _local(centre, axes)
    wide = thick if wide is None else wide

    def field(x, y, z):
        u, v, w = local(x, y, z)
        return np.maximum(np.abs(np.hypot(u, w) - radius) - thick, np.abs(v) - wide)
    return field


def union(*shapes):
    def field(x, y, z):
        result = shapes[0](x, y, z)
        for shape in shapes[1:]:
            result = np.minimum(result, shape(x, y, z))
        return result
    return field


def blend(k, *shapes):
    """A union whose seams are filled up, k blocks wide."""
    def field(x, y, z):
        result = shapes[0](x, y, z)
        for shape in shapes[1:]:
            other = shape(x, y, z)
            h = np.maximum(k - np.abs(result - other), 0) / k
            result = np.minimum(result, other) - h * h * k / 4
        return result
    return field


def both(*shapes):
    def field(x, y, z):
        result = shapes[0](x, y, z)
        for shape in shapes[1:]:
            result = np.maximum(result, shape(x, y, z))
        return result
    return field


def minus(shape, *holes):
    return both(shape, *(lambda x, y, z, hole=hole: -hole(x, y, z) for hole in holes))


def grown(shape, by):
    return lambda x, y, z: shape(x, y, z) - by


def moved(shape, by):
    return lambda x, y, z: shape(x - by[0], y - by[1], z - by[2])


def half_space(point, normal):
    """Everything behind a plane; `normal` points out of it."""
    n = _v(normal) / np.linalg.norm(normal)
    return lambda x, y, z: (x - point[0]) * n[0] + (y - point[1]) * n[1] + (z - point[2]) * n[2]


# ---- Cutting it into blocks

def carve(d, parts, low, high, bias=0.5, keep=False, only_full=()):
    """Draws the shape into the design. `parts` are (shape, material); where they overlap, the later one is seen.
    Only layers low to high. A corner is filled if more than `bias` of it lies inside. `keep` spares what was there."""
    size = d.size
    tall = high - low + 1
    at = (np.arange(size * FINE) + 0.5) / FINE
    up = low + (np.arange(tall * FINE) + 0.5) / FINE
    x, y, z = np.meshgrid(at, up, at, indexing="ij")
    owner = np.full(x.shape, -1)
    for i, (shape, _) in enumerate(parts):
        owner[shape(x, y, z) <= 0] = i
    half = FINE // 2
    inside = (owner >= 0).astype(float)
    corners = inside.reshape(size * 2, half, tall * 2, half, size * 2, half).mean(axis=(1, 3, 5))
    count = 0
    for bx in range(size):
        for by in range(tall):
            for bz in range(size):
                have = np.array([corners[bx * 2 + c[0], by * 2 + c[1], bz * 2 + c[2]] for c in CORNERS])
                if have.max() <= bias:
                    continue
                gain = MATRIX @ (have - bias)
                best = int(np.argmax(gain - 0.001 * MATRIX.sum(axis=1)))
                if gain[best] <= 0.12:
                    continue
                cell = owner[bx * FINE:bx * FINE + FINE, by * FINE:by * FINE + FINE, bz * FINE:bz * FINE + FINE]
                seen = cell[cell >= 0]
                material = parts[int(np.bincount(seen).argmax())][1]
                if keep and d.get(bx, low + by, bz) is not None:
                    continue
                d.set(bx, low + by, bz, material if best == 0 or material in only_full else shaped(material, PATTERNS[best][0]))
                count += 1
    return count


def shaped(material, ending):
    """oxidized copper blocks and the like have no stairs of their own, so cut copper lends its shapes."""
    base = {"terracotta": "brick", "bricks": "brick"}.get(material, material)
    if base.endswith("_bricks"):
        base = base[:-1]
    if base == "smooth_quartz_block":
        base = "smooth_quartz"
    return base + ending
