"""What the turbine hall and the control house of the power station share: windows, pipes, lamps, furniture, and the company's sign."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import SIDES, opposite, slab, stairs

BLUE, WHITE, PALE, GREY, DARK = "light_blue_concrete", "white_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate"
LAGGING = "smooth_quartz"
LAMP = "redstone_lamp"
BARS = "iron_bars"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def lever(face="floor", facing="north"):
    return f"lever[face={face},facing={facing}]"


def button(face="floor", facing="north"):
    return f"stone_button[face={face},facing={facing}]"


class Pen:
    """Draws on one design."""

    def __init__(self, design):
        self.d = design

    def face(self, side, plane):
        """put(along, layer, out, block), where out 0 is the plane of this façade and 1 stands before it."""
        dx, dz = SIDES[side]
        if dx:
            return lambda a, y, out, block: self.d.set(plane + dx * out, y, a, block)
        return lambda a, y, out, block: self.d.set(a, y, plane + dz * out, block)

    def window(self, side, plane, a1, a2, y1, y2, arch=False, sill=True, every=5, glass="glass_pane"):
        """A deep window through two skins: the opening in the outer one (plane), the glass in the inner one."""
        put = self.face(side, plane)
        low, high = ("north", "south") if SIDES[side][0] else ("west", "east")
        middle, half = (a1 + a2) / 2, (a2 - a1 + 1) / 2
        for a in range(a1, a2 + 1):
            crown = y2 if not arch else round(y2 - half + math.sqrt(max(0, half ** 2 - (a - middle) ** 2)))
            for y in range(y1, crown + 1):
                put(a, y, 0, "air")
                put(a, y, -1, BARS if (y - y1) % every == every - 1 and y < crown or a2 - a1 >= 5 and a in (a1 + (a2 - a1) // 2 - 1, a2 - (a2 - a1) // 2 + 1) else glass)
            if arch and crown < y2 and half >= 2:
                put(a, crown, 0, stairs("trim", low if a < middle else high, top=True))
            if sill:
                put(a, y1 - 1, 0, "trim")
                put(a, y1 - 1, 1, slab("trim", top=True))

    def cornice(self, side, plane, a1, a2, y, material="trim"):
        put = self.face(side, plane)
        for a in range(a1, a2 + 1):
            put(a, y, 1, stairs(material, opposite(side), top=True))

    def pipe(self, points, body=LAGGING, band=PALE, every=5, start=2):
        """A round pipe three blocks thick along these points, which lie on one axis from each to the next."""
        d = self.d
        for (x1, y1, z1), (x2, y2, z2) in zip(points, points[1:]):
            axis = 0 if x1 != x2 else 1 if y1 != y2 else 2
            a, b = (x1, y1, z1), (x2, y2, z2)
            step = 1 if b[axis] > a[axis] else -1
            for n in range(a[axis], b[axis] + step, step):
                belt = (n - start) % every == 0
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        at = list(a)
                        others = [k for k in range(3) if k != axis]
                        at[axis] = n
                        at[others[0]] += i
                        at[others[1]] += j
                        if belt:
                            block = band
                        elif i and j and axis != 1:
                            up, side = (i, j) if axis == 0 else (j, i)
                            if axis == 2:
                                facing = "east" if side < 0 else "west"
                            else:
                                facing = "south" if side < 0 else "north"
                            block = stairs(body, facing, top=up < 0) + ""
                        else:
                            block = body
                        d.set(*at, block)
        for x, y, z in points[1:-1]:
            d.box(x - 1, y - 1, z - 1, x + 1, y + 1, z + 1, body)

    def sign(self, put, a, y, size=1, out=0, colour=BLUE):
        """Three rising bars, each `size` wide with as much between, its lower left corner at a, y."""
        for n in range(3):
            for i in range(size):
                for up in range((n + 1) * size * 2 if size > 1 else n + 1):
                    put(a + n * (size + 1) + i, y + up, out, colour)

    def cabinet(self, x, y, z, side, number, high=3, colour=PALE):
        """A switch cabinet with its front to this side."""
        d, (dx, dz) = self.d, SIDES[side]
        d.box(x, y, z, x, y + high - 1, z, [colour, WHITE, colour][number % 3])
        if number % 4 == 1:
            d.set(x, y + high - 1, z, LAMP)
        if number % 5 == 3:
            d.set(x, y + 1, z, f"observer[facing={side}]")
        elif number % 3 != 2:
            d.set(x + dx, y + 1, z + dz, [lever, button][number % 2]("wall", side))

    def plant(self, x, y, z, kind="potted_fern"):
        self.d.set(x, y, z, kind)
