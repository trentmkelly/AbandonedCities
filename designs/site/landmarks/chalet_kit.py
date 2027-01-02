"""Parts for the small houses of the mountain resort: low roofs with snow and stones, carved balconies, stoves, bunks, skis. Saves nothing."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import SIDES, Design, log, opposite, slab, split, stairs

RED, CREAM = "red_concrete", "smooth_sandstone"
LAMP = "redstone_lamp"
BARE = "north=false,east=false,south=false,west=false"


def plot(id, name, size=17, **more):
    """Everything up here lies under snow."""
    d = Design(id, name, size=size, world="site", **more)
    d.box(0, 0, 0, size - 1, 0, size - 1, "snow_block")
    return d


def drifts(d, keep=lambda x, z: False, deepest=3, y=1):
    """Snow on every free block of the ground, deeper in some places than in others."""
    a, b = d.random.random() * 6, d.random.random() * 6
    for x in range(d.size):
        for z in range(d.size):
            if d.get(x, y, z) is None and d.get(x, y - 1, z) == "snow_block" and not keep(x, z):
                layers = round(1 + deepest * (0.5 + 0.5 * math.sin(x * 0.7 + a) * math.cos(z * 0.6 + b)) - 0.6 + d.random.random() * 0.6)
                if layers > 0:
                    d.set(x, y, z, f"snow[layers={min(layers, 7)}]")


def face(d, side, plane):
    """put(a, y, out, block) on a wall: a runs along it, `out` blocks in front of it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def panel(side, material="wood"):
    """An open trapdoor that lies against the block behind it, seen from `side`."""
    return f"{material}_trapdoor[facing={side},half=bottom,open=true]"


def board(side, material="wood"):
    """An open trapdoor on the edge of its block that is turned to `side`, as in a railing."""
    return panel(opposite(side), material)


def window(d, side, plane, a1, a2, y1, y2, shutter="mangrove", box=False, frame=CREAM, sill=True, pane="glass_pane"):
    put = face(d, side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, pane)
        if frame:
            put(a, y2 + 1, 0, frame)
            put(a, y1 - 1, 0, frame)
        if sill:
            put(a, y1 - 1, 1, slab("wood" if box else "trim", top=True))
        if box:
            put(a, y1, 1, "potted_spruce_sapling" if (a + y1) % 2 else "potted_red_tulip")
    if shutter:
        for a in (a1 - 1, a2 + 1):
            for y in range(y1, y2 + 1):
                put(a, y, 1, panel(side, shutter))


def doorway(d, side, plane, a, y=1, material="wood", frame=CREAM, open=False):
    put = face(d, side, plane)
    for b in (a - 1, a + 1):
        for up in range(3):
            put(b, y + up, 0, frame)
    put(a, y + 2, 0, frame)
    dx, dz = SIDES[side]
    d.door(a if dz else plane, y, plane if dz else a, opposite(side), material, open=open)


def shell(d, x1, z1, x2, z2, floors, top, low="wall", high="wood", floor="floor"):
    """Stone below, wood above. `floors` are the layers of the floors above the ground; the roof starts on top of layer `top`."""
    d.box(x1, 0, z1, x2, 0, z2, "foundation")
    d.box(x1 + 1, 0, z1 + 1, x2 - 1, 0, z2 - 1, floor)
    first = floors[0] if floors else top + 1
    d.walls(x1, 1, z1, x2, first - 1, z2, lambda x, y, z: "foundation" if y == 1 else low)
    if floors:
        d.walls(x1, first, z1, x2, top, z2, high)
        for y in floors:
            d.box(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, floor)
            for x in range(x1, x2 + 1):
                d.set(x, y, z1, log(axis="x"))
                d.set(x, y, z2, log(axis="x"))
            for z in range(z1 + 1, z2):
                d.set(x1, y, z, log(axis="z"))
                d.set(x2, y, z, log(axis="z"))
        for x in (x1, x2):
            for z in (z1, z2):
                d.box(x, first + 1, z, x, top, z, log())
    for y in range(1, first):
        for x, dx in ((x1, 1), (x2, -1)):
            for z, dz in ((z1, 1), (z2, -1)):
                d.set(x, y, z, "trim")
                d.set(x + dx * (y % 2), y, z + dz * (1 - y % 2), "trim")


def cellar(d, x1, z1, x2, z2, floor="paving_2"):
    d.box(x1, -4, z1, x2, -4, z2, floor)
    d.dig(x1, -3, z1, x2, -1, z2)


def flight(d, x, y, z, facing, rise, material="wood", under="wood", clear=3, width=1):
    """Like the one of the kit, but it also goes down into cellars."""
    dx, dz = SIDES[facing]
    for w in range(width):
        for i in range(rise):
            px, pz = x + dx * i + abs(dz) * w, z + dz * i + abs(dx) * w
            for up in range(1, clear + 1):
                d.set(px, y + i + up, pz, "air")
            d.set(px, y + i, pz, stairs(material, facing))
            if under and i:
                d.set(px, y + i - 1, pz, under)


class Roof:
    """A broad low roof that rises half a block for each block, its eaves on layer y. The rectangle includes the overhang."""

    def __init__(self, d, x1, z1, x2, z2, y, ridge="z", material="roof"):
        self.d, self.y, self.ridge, self.material = d, y, ridge, material
        self.a1, self.a2, self.c1, self.c2 = (z1, z2, x1, x2) if ridge == "z" else (x1, x2, z1, z2)
        self.bare = {}
        for c in range(self.c1, self.c2 + 1):
            for a in range(self.a1, self.a2 + 1):
                edge = a in (self.a1, self.a2)
                name = "wood" if edge else material
                self.put(a, self.at(c), c, name if self.full(c) else slab(name))

    def deep(self, c):
        return min(c - self.c1, self.c2 - c)

    def at(self, c):
        """The layer of the roof over this row."""
        return self.y + self.deep(c) // 2

    def full(self, c):
        return self.deep(c) % 2 == 1

    def put(self, a, h, c, block):
        self.d.set(*((c, h, a) if self.ridge == "z" else (a, h, c)), block)

    def get(self, a, h, c):
        return self.d.get(*((c, h, a) if self.ridge == "z" else (a, h, c)))

    def beams(self, rows, a1=None, a2=None, block="wood_beam"):
        """Purlins under it, whose ends show in front of the house."""
        for c in rows:
            for a in range(self.a1 + 1 if a1 is None else a1, (self.a2 - 1 if a2 is None else a2) + 1):
                self.put(a, self.at(c) - 1, c, log(block, self.ridge))

    def gable(self, a, c1, c2, low, fill="wood"):
        """The triangle of a wall, from layer `low` up to the roof."""
        for c in range(c1, c2 + 1):
            for h in range(low, self.at(c)):
                self.put(a, h, c, fill(c, h) if callable(fill) else fill)

    def cover(self, patches=3, stones=3, reach=3.4):
        """Snow that has not slid off yet, and the stones that hold the shingles."""
        r = self.d.random
        spots = [(r.uniform(self.a1, self.a2), r.uniform(self.c1, self.c2), r.uniform(reach * 0.6, reach)) for _ in range(patches)]
        for c in range(self.c1, self.c2 + 1):
            for a in range(self.a1, self.a2 + 1):
                h = self.at(c)
                over = h + 1
                if self.get(a, over, c) is not None or self.get(a, h, c) is None:
                    continue
                if any(math.hypot((a - p) * 0.8, c - q) < s for p, q, s in spots):
                    if self.full(c):
                        self.put(a, over, c, "snow_block")
                    else:
                        self.put(a, h, c, "wood" if a in (self.a1, self.a2) else self.material)
                        self.put(a, over, c, "snow[layers=5]")
                elif stones and self.full(c) and self.deep(c) < (self.c2 - self.c1) / 2 - 1 and (a + self.deep(c)) % stones == 0 and self.a1 < a < self.a2:
                    self.put(a, over, c, ("cobblestone_slab", "andesite_slab", "stone_slab")[(a * 7 + c * 3) % 3] + "[type=bottom]")


def chimney(d, x1, z1, x2, z2, low, top, block="foundation", clear=True):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(low, top + 1):
                d.set(x, y, z, block)
            d.set(x, top, z, "trim")
            d.set(x, top + 1, z, slab("trim"))


def railing(d, cells, y, every=2, post="wood_fence", material="wood"):
    """Carved boards: cells are (x, z, side) with the side that is turned outwards."""
    for i, (x, z, side) in enumerate(cells):
        d.set(x, y, z, board(side, material))


def balcony(d, side, plane, a1, a2, y, deep=2, material="wood", ends=True, posts=()):
    """In front of a wall on `plane`: floor on layer y, boards around it, brackets below."""
    put = face(d, side, plane)
    low, high = ("west", "east") if SIDES[side][1] else ("north", "south")
    along = "x" if SIDES[side][1] else "z"
    for a in range(a1, a2 + 1):
        for out in range(1, deep + 1):
            put(a, y, out, log(axis=along) if out == deep else slab("wood", top=True))
        put(a, y + 1, deep, board(side, material))
    if ends:
        for out in range(1, deep):
            put(a1, y + 1, out, board(low, material))
            put(a2, y + 1, out, board(high, material))
    for a in (a1, a2, *posts):
        for out in range(1, deep):
            put(a, y, out, log(axis="z" if along == "x" else "x"))
        put(a, y - 1, 1, stairs("wood", opposite(side), top=True))


def stove(d, x, y, z, facing, tile="dark_prismarine", rim="prismarine_bricks", top=None, pipe=None):
    """A tiled stove, two by two, with a bench to warm your back. x, z is the corner next to its little iron door, on the left as you look at it."""
    dx, dz = SIDES[facing]
    sx, sz = -dz, dx
    for b in (0, 1):
        for back in (0, 1):
            px, pz = x + sx * b - dx * back, z + sz * b - dz * back
            d.set(px, y, pz, rim)
            d.set(px, y + 1, pz, tile)
            d.set(px, y + 2, pz, f"{rim if rim != 'prismarine_bricks' else 'prismarine_brick'}_slab[type=bottom]" if top is None else top)
    d.set(x, y, z, f"blast_furnace[facing={facing},lit=false]")
    if pipe:
        px, pz = x - dx, z - dz
        for up in range(y + 2, pipe + 1):
            d.set(px, up, pz, tile if up == y + 2 else "stone_brick_wall")


def bunk(d, x, y, z, facing, low="red", high="white"):
    """Two beds over one another; the ladder is at the foot end, on the floor in front of it."""
    dx, dz = SIDES[facing]
    d.bed(x, y, z, facing, low)
    for i in (0, 1):
        d.set(x + dx * i, y + 1, z + dz * i, slab("wood", top=True))
    d.bed(x, y + 2, z, facing, high)


def boots(d, spots, y=1):
    """Pairs of boots: candles have just the right size."""
    for i, (x, z) in enumerate(spots):
        d.set(x, y, z, f"{('brown', 'black', 'gray', 'red')[i % 4]}_candle[candles=2,lit=false]")


def ski(d, x, y, z, colour="red", high=2):
    for up in range(high):
        d.set(x, y + up, z, f"{colour}_stained_glass_pane[{BARE}]")


def firewood(d, x1, z1, x2, z2, y1, y2, axis, neat=True):
    """Split logs, stacked with their ends to the outside."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(y1, y2 + 1):
                if y < y2 or neat or d.random.random() < 0.6:
                    d.set(x, y, z, log(d.random.choice(["spruce_log", "spruce_log", "birch_log", "stripped_spruce_log"]), axis))


def lamp(d, x, y, z, side=None):
    d.set(x, y, z, LAMP)
    if side:
        dx, dz = SIDES[side]
        d.set(x + dx, y, z + dz, slab("wood", top=True))


def peaks(d, side, plane, a, y, out=1, block=RED, back=None):
    """The sign of the resort: a mountain with two peaks, seven wide and four high. a, y is its lower left corner."""
    put = face(d, side, plane)
    rows = ["..#....", ".###.#.", "#######"] if back is None else ["..#....", ".###.#.", "#######"]
    for up, row in enumerate(reversed(rows)):
        for i, cell in enumerate(row):
            if cell == "#" or back:
                put(a + i, y + up, out, block if cell == "#" else back)


def snowman(d, x, z, facing="south"):
    dx, dz = SIDES[facing]
    for y in (1, 2):
        d.set(x, y, z, "snow_block")
        d.set(x + dx, y, z + dz, f"polished_blackstone_button[face=wall,facing={facing},powered=false]")
    d.set(x, 3, z, "flower_pot")


def fir(d, x, y, z, high=8, snow=True):
    """A narrow fir, white on its upper sides."""
    for up in range(high):
        d.set(x, y + up, z, "spruce_log[axis=y]")
    for up in range(2, high + 2):
        left = high + 1 - up
        r = 0 if left == 0 else 1 if left < 3 else (2 if left % 2 else 1) if left < 7 or high < 9 else (3 if left % 2 else 2)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= r + (r > 1) and 0 <= x + dx < d.size and 0 <= z + dz < d.size and d.get(x + dx, y + up, z + dz) is None:
                    d.set(x + dx, y + up, z + dz, "spruce_leaves[persistent=true]")
    if snow:
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                column = [up for up in range(2, high + 2) if "leaves" in str(d.get(x + dx, y + up, z + dz))]
                if column and d.get(x + dx, y + max(column) + 1, z + dz) is None:
                    d.set(x + dx, y + max(column) + 1, z + dz, "snow[layers=2]")


def canvas(d, side, plane, a, y, rows):
    """A painting, set into a wall. Rows from top to bottom, block names."""
    put = face(d, side, plane)
    for up, row in enumerate(reversed(rows)):
        for i, block in enumerate(row):
            if block:
                put(a + i, y + up, 0, block)


def sledge(d, x, y, z, facing, load="red_carpet", long=3):
    """Low, on runners, its front bent up. x, z is the rear end."""
    dx, dz = SIDES[facing]
    for i in range(long):
        d.set(x + dx * i, y, z + dz * i, slab("spruce"))
    d.set(x + dx * long, y, z + dz * long, stairs("spruce", facing))
