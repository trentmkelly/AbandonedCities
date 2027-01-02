"""What the ships on the breakers' beach and their yard have in common: round hulls, rust that spreads in blooms, little
ships on stands, rope, seats and stores. Draws nothing by itself. `d` is always the design to draw into."""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, Design, log, opposite, slab, stairs, turned

WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
BROWN, OXIDE, AMBER = "brown_concrete", "red_terracotta", "orange_terracotta"
STEEL = "polished_deepslate"
LAMP = "redstone_lamp"
BARS = "iron_bars"
PANE = "glass_pane"
SALT, BLUSH, VERDIGRIS = "waxed_cut_copper", "waxed_exposed_cut_copper", "waxed_weathered_cut_copper"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def flap(material, facing, open=True, half="bottom"):
    """A trapdoor: open it stands upright against the block behind it and looks towards `facing`."""
    return f"{material}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def button(facing, material="stone"):
    return f"{material}_button[face=wall,facing={facing}]"


def chip(material="stone"):
    """A button lying on a table."""
    return f"{material}_button[face=floor,facing=north]"


def sign(facing, material="spruce"):
    return f"{material}_wall_sign[facing={facing}]"


# ------------------------------------------------------------------------------------------------ Smooth noise and what it paints

class Noise:
    """Smooth hills and hollows in space. `share(at)` says which part of all places lies lower than this one, from 0 to 1."""

    def __init__(self, seed, sx, sy, sz):
        self.seed, self.scale = seed, (sx, sy, sz)
        self.corners = {}
        picker = random.Random(f"{seed}-sample")
        self.sorted = sorted(self.raw(picker.uniform(0, 400), picker.uniform(0, 400), picker.uniform(0, 400)) for _ in range(1500))

    def corner(self, *at):
        if at not in self.corners:
            self.corners[at] = random.Random(f"{self.seed}{at}").random()
        return self.corners[at]

    def one(self, x, y, z, layer):
        cells = []
        for value in (x, y, z):
            low = math.floor(value)
            t = value - low
            cells.append((low, t * t * (3 - 2 * t)))
        total = 0
        for i in range(8):
            weight, at = 1, [layer]
            for k, (low, t) in enumerate(cells):
                up = i >> k & 1
                weight *= t if up else 1 - t
                at.append(low + up)
            total += weight * self.corner(*at)
        return total

    def raw(self, x, y, z):
        a, b, c = x / self.scale[0], y / self.scale[1], z / self.scale[2]
        return 0.72 * self.one(a, b, c, 0) + 0.28 * self.one(a * 2.3, b * 2.3, c * 2.3, 1)

    def share(self, x, y, z):
        import bisect
        return bisect.bisect(self.sorted, self.raw(x, y, z)) / len(self.sorted)


class Rust:
    """Rust in blooms: amber at the rim, red further in, brown where it has eaten deepest."""

    def __init__(self, seed, sx=6, sy=5, sz=7):
        self.noise = Noise(seed, sx, sy, sz)

    def on(self, paint, x, y, z, amount):
        """The paint, or the rust that has taken its place on this share of the surface."""
        deep = self.noise.share(x, y, z) - (1 - amount)
        if deep < 0:
            return paint
        deep /= max(amount, 0.01)
        return AMBER if deep < 0.22 else OXIDE if deep < 0.62 else BROWN


# ------------------------------------------------------------------------------------------------ Hulls

class Ship(Design):
    """Once `closed`, whatever is put inside her leaves the plates of her hull alone."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.plates, self.closed = set(), False

    def set(self, x, y, z, block):
        if not (self.closed and (int(x), int(y), int(z)) in self.plates):
            super().set(x, y, z, block)

    def clear(self, x1, y1, z1, x2, y2, z2):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    if not (self.closed and (x, y, z) in self.plates):
                        self.blocks.pop((x, y, z), None)

    def breach(self, x1, y1, z1, x2, y2, z2):
        """A hole, plates and all."""
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                for x in range(x1, x2 + 1):
                    self.blocks.pop((x, y, z), None)
                    self.plates.discard((x, y, z))


class Hull:
    """A hull that lies along z. half(y, z) is half its width there, or below 0 where there is none."""

    def __init__(self, d, cx, half, y1, y2, z1, z2):
        self.d, self.cx, self.half = d, cx, half
        self.y1, self.y2, self.z1, self.z2 = y1, y2, z1, z2
        self.cells = {(x, y, z) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1) for w in (half(y, z),) if w >= 0
                      for x in range(math.ceil(cx - max(w, 0.4)), math.floor(cx + max(w, 0.4)) + 1)}
        self.skin = {(x, y, z) for x, y, z in self.cells if any((x + a, y, z + b) not in self.cells for a in (-1, 0, 1) for b in (-1, 0, 1)) or (x, y - 1, z) not in self.cells}

    def draw(self, paint):
        for at in self.skin:
            block = paint(*at)
            if block:
                self.d.set(*at, block)
                self.d.plates.add(at)

    def deck(self, y, block, z1=-99, z2=999):
        """Planks from side to side."""
        for x, h, z in self.cells:
            if h == y and z1 <= z <= z2 and (x, h, z) not in self.skin:
                self.d.set(x, h, z, block)

    def wall(self, z, y1, y2, block):
        """A bulkhead across the ship."""
        for x, h, c in self.cells:
            if c == z and y1 <= h <= y2 and (x, h, c) not in self.skin:
                self.d.set(x, h, c, block)

    def side(self, y, z, side):
        """x of the outermost plate on one side: -1 is west, 1 east. None if there is no hull."""
        xs = [x for x in range(self.cx - 20, self.cx + 21) if (x, y, z) in self.cells]
        return None if not xs else min(xs) if side < 0 else max(xs)

    def soften(self, material):
        """Rounds her belly: stairs upside down wherever she steps out. material(x, y, z) names something that has stairs."""
        for x, y, z in {(x, y - 1, z) for x, y, z in self.skin if y > 1 and (x, y - 1, z) not in self.cells}:
            inward = "west" if x > self.cx else "east"
            for side in (inward, "north", "south"):
                dx, dz = SIDES[side]
                if (x + dx, y, z + dz) in self.cells and self.d.get(x, y, z) is None:
                    self.d.set(x, y, z, stairs(material(x, y, z), side, top=True))
                    break


# ------------------------------------------------------------------------------------------------ Things

def small_boat(d, x, y, z, length=7, wide=3, hull=WHITE, inside="spruce", rim=None, cover=None, axis="z"):
    """An open boat, pointed at both ends, with its lowest corner at x, y, z. Two layers high."""
    part = {}
    middle = (wide - 1) / 2
    for i in range(length):
        end = min(i, length - 1 - i)
        half = middle if end >= 2 or wide == 3 and end >= 1 else middle - (1 if end == 1 else 2 if wide > 3 else 1)
        for w in range(wide):
            if abs(w - middle) > max(half, 0):
                continue
            edge = abs(w - middle) >= max(half, 0) or end == 0
            if end:
                part[w, 0, i] = hull
            part[w, 1, i] = (rim or hull) if edge else cover if cover else None
            if not edge and not cover and end in (1, 3):
                part[w, 1, i] = slab(inside)
    for (w, h, i), block in part.items():
        if block:
            d.set(*((x + w, y + h, z + i) if axis == "z" else (x + i, y + h, z + w)), block)


def model(d, x, y, z, kind, axis="x"):
    """A little ship, three long, on the layer y. Its bow points east, or south if the axis is z."""
    def put(i, h, block):
        d.set(*((x + i, y + h, z) if axis == "x" else (x, y + h, z + i)), turned(block, 1) if axis == "z" else block)
    hulls = {"old": "spruce", "ferry": "warped", "trawler": "mangrove", "freighter": "nether_brick", "tug": "polished_blackstone", "liner": "deepslate_tile"}
    wood = hulls[kind]
    put(0, 0, stairs(wood, "east", top=True))
    put(1, 0, slab(wood, top=True))
    put(2, 0, stairs(wood, "west", top=True))
    if kind == "old":
        sail = "white_stained_glass_pane[east=false,north=true,south=true,west=false]"
        for i, high in enumerate((1, 2, 2)):                        # Square sails, one behind the other
            for h in range(1, high + 1):
                put(i, h, sail)
    elif kind == "ferry":
        put(0, 1, slab("smooth_quartz"))
        put(1, 1, "smooth_quartz")
        put(2, 1, slab("smooth_quartz"))
    elif kind == "trawler":
        put(0, 1, "iron_bars")
        put(2, 1, "white_wool")
    elif kind == "freighter":
        put(0, 1, WHITE)
        put(1, 1, slab("waxed_cut_copper"))
        put(2, 1, slab("waxed_cut_copper"))
    elif kind == "tug":
        put(1, 1, "red_wool")
        put(1, 2, "flower_pot")
    elif kind == "liner":
        for i in range(3):
            put(i, 1, "smooth_quartz")
        put(0, 2, "flower_pot")
        put(1, 2, "flower_pot")


def car(d, x, y, z, colour, south=True, load=None, kind="car"):
    """Two wide and four long, parked along z. Needs a free block on both sides for its wheels."""
    for w in (0, 1):
        for i in range(4):
            k = i if south else 3 - i
            at = z + k
            d.set(x + w, y, at, colour)
            nose = "south" if south else "north"
            if kind == "van":
                d.set(x + w, y + 1, at, "black_stained_glass" if i == 3 else colour)
            elif i in (1, 2):
                d.set(x + w, y + 1, at, "black_stained_glass")
                d.set(x + w, y + 2, at, load if load and i == 1 else colour.replace("_concrete", "_carpet").replace("_terracotta", "_carpet"))
    for i in (0, 3):
        for a, side in ((-1, "west"), (2, "east")):
            if d.get(x + a, y, z + i) is None:
                d.set(x + a, y, z + i, button(side, "polished_blackstone"))


def rail(d, cells, y, block=BARS, gaps=()):
    """A railing round a deck whose floor lies on layer y."""
    cells = set(cells)
    for x, z in cells:
        if (x, z) not in gaps and any((x + a, z + b) not in cells for a, b in SIDES.values()) and d.get(x, y + 1, z) is None:
            d.set(x, y + 1, z, block)


def ladder(d, x, y1, y2, z, facing):
    for y in range(y1, y2 + 1):
        d.set(x, y, z, f"ladder[facing={facing}]")
