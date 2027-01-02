"""Things the crusher and the loading station of the mine have in common. Draws nothing by itself."""
import math

from kit import ORDER, SIDES, opposite, slab, stairs

ORANGE, BLACK, PALE, GREY, WHITE = "orange_concrete", "black_concrete", "light_gray_concrete", "gray_concrete", "white_concrete"
STEEL = "polished_deepslate"
IRON = "polished_andesite"
LAMP = "redstone_lamp"
BARS = "iron_bars"
GLASS = "glass_pane"
CHAIN = "iron_chain[axis=y]"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
RUBBER = "black_concrete"
BELT = "polished_blackstone_slab[type=bottom]"


def chance(x, y, z, salt=0):
    """A number from 0 to 1 that is always the same for this place."""
    n = (x * 73856093 ^ y * 19349663 ^ z * 83492791 ^ salt * 49979687) & 0xFFFFFFFF
    for _ in range(2):
        n = ((n ^ n >> 15) * 0x2C1B3C6D) & 0xFFFFFFFF
        n = ((n ^ n >> 12) * 0x297A2D39) & 0xFFFFFFFF
    return (n ^ n >> 15) / 2 ** 32


def ore(x, y, z):
    """Broken rock, reddish, with something worth digging for now and then."""
    c = chance(x, y, z)
    for share, block in ((0.34, "granite"), (0.52, "tuff"), (0.68, "andesite"), (0.82, "cobblestone"), (0.91, "stone"), (0.96, "iron_ore"), (1.01, "copper_ore")):
        if c < share:
            return block


def ore_slab(x, y, z):
    return slab(("granite", "tuff", "andesite", "cobblestone")[int(chance(x, y, z, 1) * 4)])


def rock(x, y, z):
    """Ground that giant trucks drive on."""
    c = chance(x // 2, 0, z // 2, 2) * 0.6 + chance(x, 0, z, 3) * 0.4
    return "packed_mud" if c < 0.33 else "gravel" if c < 0.6 else "coarse_dirt" if c < 0.72 else "tuff"


def hazard(x, y, z):
    """Slanting stripes."""
    return ORANGE if (x + y + z) // 2 % 2 else BLACK


class Tools:
    def __init__(self, d):
        self.d = d

    def face(self, side, plane):
        """A pen for one façade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
        dx, dz = SIDES[side]
        if dx:
            return lambda a, y, out, block: self.d.set(plane + dx * out, y, a, block)
        return lambda a, y, out, block: self.d.set(a, y, plane + dz * out, block)

    def window(self, side, plane, a1, a2, y1, y2, sill=True, deep=False, mullion=0):
        """Glass in the wall, or one block behind it if `deep`, with a stone sill and head."""
        put = self.face(side, plane)
        for a in range(a1, a2 + 1):
            for y in range(y1, y2 + 1):
                if deep:
                    put(a, y, 0, "air")
                put(a, y, -1 if deep else 0, BARS if mullion and (y - y1) % mullion == mullion - 1 else GLASS)
            put(a, y2 + 1, 0, "trim")
            if sill:
                put(a, y1 - 1, 0, "trim")
                put(a, y1 - 1, 1, slab("trim", top=True))

    def pier(self, side, plane, a1, a2, y1, y2, block="accent", out=1):
        put = self.face(side, plane)
        for a in range(a1, a2 + 1):
            for y in range(y1, y2 + 1):
                put(a, y, out, block)
            put(a, y2 + 1, out, slab("trim"))

    def diamond(self, side, plane, a0, y0, r, out=1):
        """The sign of the mine: a hollow diamond that stands on its tip."""
        put = self.face(side, plane)
        for a in range(-r - 1, r + 2):
            for y in range(-r - 1, r + 2):
                n = abs(a) + abs(y)
                if n <= r + 1:
                    put(a0 + a, y0 + y, out, ORANGE if r - 1 <= n <= r else BLACK)

    def wheel(self, ca, cy, plane, r, axis="z", rim=BLACK, spoke=ORANGE, hub=IRON, spokes=6, turn=0.2, inner=None):
        """A wheel one block thick; its axle runs along `axis`."""
        inner = r - 1 if inner is None else inner
        for a in range(-math.ceil(r), math.ceil(r) + 1):
            for y in range(-math.ceil(r), math.ceil(r) + 1):
                n = math.hypot(a, y)
                block = None
                if n <= r + 0.3:
                    if n > inner + 0.3:
                        block = rim
                    elif n < 1.1:
                        block = hub
                    else:
                        angle = (math.atan2(y, a) + turn) % (math.tau / spokes)
                        if min(angle, math.tau / spokes - angle) * n < 0.55:
                            block = spoke
                if block:
                    self.d.set(*((ca + a, cy + y, plane) if axis == "z" else (plane, cy + y, ca + a)), block)

    def tyre(self, cx, y, cz, r=2.3, layers=2):
        """A giant tyre lying on its side."""
        self.d.cylinder(cx, y, cz, r, y + layers - 1, lambda x, y, z: RUBBER if (x + z) % 2 or math.hypot(x - cx, z - cz) < r - 0.7 else "polished_blackstone", inner=min(1.2, r - 1.2))

    def heap(self, cx, cz, y, height, slope=1.0, inside=lambda x, z: True, block=ore):
        """A cone of rock with its foot on layer y, smoothed with slabs. Steps of half a block can be walked up."""
        r = math.ceil(height / slope) + 1
        for x in range(round(cx) - r, round(cx) + r + 1):
            for z in range(round(cz) - r, round(cz) + r + 1):
                if not (0 <= x < self.d.size and 0 <= z < self.d.size) or not inside(x, z):
                    continue
                h = round(2 * (height - math.hypot(x - cx, z - cz) * slope + chance(x, 0, z, 5) * 0.7))
                if h > 0:
                    self.d.box(x, y, z, x, y + h // 2 - 1, z, block) if h > 1 else None
                    if h % 2:
                        self.d.set(x, y + h // 2, z, ore_slab(x, y, z))

    def rail(self, x1, y, z1, x2, z2, block=BARS):
        """A railing that leaves alone what already stands there."""
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if self.d.get(x, y, z) is None:
                    self.d.set(x, y, z, block)

    def mast(self, x, y, z, height, towards):
        """Floodlights on a pole."""
        dx, dz = SIDES[towards]
        self.d.box(x, y, z, x, y, z, "foundation")
        self.d.box(x, y + 1, z, x, y + height, z, "polished_blackstone_wall")
        self.d.box(x - abs(dz), y + height + 1, z - abs(dx), x + abs(dz), y + height + 1, z + abs(dx), LAMP)
        self.d.box(x - abs(dz), y + height + 2, z - abs(dx), x + abs(dz), y + height + 2, z + abs(dx), slab("polished_blackstone"))
