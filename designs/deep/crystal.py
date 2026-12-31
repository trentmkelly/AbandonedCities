"""Cut crystals and round rooms for the sunken city. Draws nothing itself.

A crystal is a prism with flat facets along a leaning axis that ends in a point. Every facet can have its own block, which is what makes it look cut."""
import math


def _unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def _dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def _cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


class Crystal:
    """From the middle of its foot to its tip, in blocks; the block x, y, z has its middle at x, y, z. `radius` reaches to the facets, `point` is the
    length of the part that tapers, `turn` in degrees twists the facets, and `uneven` pushes the facets in or out one by one, as in grown crystals."""

    def __init__(self, foot, tip, radius, point=None, sides=6, turn=0.0, uneven=(), foot_radius=None):
        self.foot, self.tip, self.radius, self.sides = foot, tip, radius, sides
        self.axis = _unit([b - a for a, b in zip(foot, tip)])
        self.length = math.dist(foot, tip)
        self.point = radius * 2 if point is None else point
        self.foot_radius = radius if foot_radius is None else foot_radius
        side = _unit(_cross(self.axis, (0, 0, 1) if abs(self.axis[2]) < .9 else (1, 0, 0)))
        other = _cross(self.axis, side)
        self.facets = []
        for i in range(sides):
            a = math.radians(turn + i * 360 / sides)
            self.facets.append((tuple(math.cos(a) * p + math.sin(a) * q for p, q in zip(side, other)), uneven[i % len(uneven)] if uneven else 0.0))

    def depth(self, x, y, z):
        """(how far inside, nearest facet, how much further the next facet is, how far along the axis). Negative is outside."""
        at = (x - self.foot[0], y - self.foot[1], z - self.foot[2])
        along = _dot(at, self.axis)
        if along < -.6:
            return along, 0, 9, along
        r = self.foot_radius + (self.radius - self.foot_radius) * min(1, along / max(1e-6, self.length - self.point))
        taper = max(0.0, along - (self.length - self.point)) / self.point
        far = sorted((r * (1 - taper) + push * (1 - taper) - _dot(at, normal), i) for i, (normal, push) in enumerate(self.facets))
        return far[0][0] + .35, far[0][1], far[1][0] - far[0][0], along

    def cells(self, size, low, high):
        for y in range(low, high + 1):
            for x in range(size):
                for z in range(size):
                    found = self.depth(x, y, z)
                    if found[0] >= 0:
                        yield (x, y, z), found

    def draw(self, d, blocks, low=1, high=44, edge=None, core=None, hollow=False, sharp=.55):
        """`blocks`: one for each facet, going round. `edge` is for the seams between them, `core` for what lies deeper than the skin; `hollow` leaves that
        out. Any of them may be a function of x, y, z. Returns the cells inside the skin."""
        inside = dict(self.cells(d.size, low, high))
        deep = set()
        for (x, y, z), (_, facet, next_one, _) in inside.items():
            if all(at in inside for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z))):
                deep.add((x, y, z))
                if hollow:
                    d.clear(x, y, z, x, y, z)
                else:
                    d.set(x, y, z, core or blocks[facet % len(blocks)])
            else:
                d.set(x, y, z, edge if edge and next_one < sharp else blocks[facet % len(blocks)])
        return deep
