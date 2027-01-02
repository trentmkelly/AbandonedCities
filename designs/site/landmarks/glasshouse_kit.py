"""Shared by the glasshouses: one unit of the great grid, 47 x 47, with its four glass roofs, and what stands in them.

  Outer walls lie on x/z 0 and 46, and each has an opening five wide (21 to 25) and four high, so that units join up in every direction.
  Two aisles cross in the middle. They leave four quarters, 20 x 20, each drawn through a `Quarter`: u and v run from 1 at the outer walls
  to 20 beside the aisles, and everything is turned to fit.
  Gutters on x 0, 11-12, 23, 34-35 and 46, layer 7; the roofs rise from layer 8 to 12. Steel frames stand on RIBS.
"""
from kit import Design, ORDER, SIDES, log, mirrored, opposite, slab, split, stairs

LIME, WHITE, PALE, GREY = "lime_concrete", "white_concrete", "light_gray_concrete", "gray_concrete"
LAMP = "redstone_lamp"
BARS = "iron_bars"
STEEL = "polished_andesite"
RIBS = (0, 5, 10, 15, 20, 26, 31, 36, 41, 46)
SPANS = (1, 13, 24, 36)                                              # First column of each roof, all ten wide
GUTTERS = (0, 11, 12, 23, 34, 35, 46)
MIDDLE = range(21, 26)
SOIL = "farmland[moisture=7]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def chance(x, y, z, salt=0):
    """A number from 0 to 1 that is always the same for the same place."""
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + salt * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65536


def slope(x):
    """The layer of the glass over this column, or None over a gutter."""
    for first in SPANS:
        if first <= x < first + 10:
            return 8 + min(x - first, first + 9 - x)


def uphill(x):
    return next("east" if x - first < 5 else "west" for first in SPANS if first <= x < first + 10)


class Quarter:
    """A pen for one quarter of the house, as if it were the north-west one."""

    def __init__(self, d, west=True, north=True):
        self.d, self.west, self.north = d, west, north

    def at(self, u, v):
        return (u if self.west else 46 - u), (v if self.north else 46 - v)

    def turn(self, block):
        if callable(block) or block is None or block == "air":
            return block
        if not self.west:
            block = mirrored(block, "x")
        return block if self.north else mirrored(block, "z")

    def set(self, u, y, v, block):
        x, z = self.at(u, v)
        self.d.set(x, y, z, self.turn(block))

    def get(self, u, y, v):
        x, z = self.at(u, v)
        return self.d.get(x, y, z)

    def box(self, u1, y1, v1, u2, y2, v2, block):
        """`block` may be a function of u, y, v."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for v in range(min(v1, v2), max(v1, v2) + 1):
                for u in range(min(u1, u2), max(u1, u2) + 1):
                    self.set(u, y, v, block(u, y, v) if callable(block) else block)

    def clear(self, u1, y1, v1, u2, y2, v2):
        (x1, z1), (x2, z2) = self.at(u1, v1), self.at(u2, v2)
        self.d.clear(x1, y1, z1, x2, y2, z2)

    def loot(self, u, y, v, table, facing):
        """`facing` as in the north-west quarter."""
        self.set(u, y, v, f"loot:{table}[facing={facing}]")

    def door(self, u, y, v, facing, material="birch", open=False):
        for up, half in ((0, "lower"), (1, "upper")):
            self.set(u, y + up, v, f"{material}_door[facing={facing},half={half},hinge=left,open={str(open).lower()}]")


def quarters(d):
    """North-west, north-east, south-west, south-east."""
    return [Quarter(d, west, north) for north in (True, False) for west in (True, False)]


# ------------------------------------------------------------------------------------------------ The shell

def shell(d, seed, open_vents=0.45, ladders=((11, 14), (35, 32)), tidy=False, holes=()):
    def pane(x, y, z):
        # Chalked against the sun, pane by pane, so that the roofs shine from afar
        bay = sum(z > rib for rib in RIBS)
        c = chance(x // 2, 3 if y > 7 else 4, bay, seed)
        if y < 8:
            return "glass" if tidy or c < 0.8 else "white_stained_glass"
        if tidy:
            return "glass" if c < 0.3 else "light_blue_stained_glass"
        return "glass" if c < 0.14 else "light_blue_stained_glass" if c < 0.84 else "white_stained_glass"

    d.box(0, 0, 0, 46, 0, 46, "paving")
    for a in range(0, 47):
        for b in (20, 26):
            d.set(a, 0, b, "paving_2")
            d.set(b, 0, a, "paving_2")
    # Walls: a low plinth, glass in white posts, a beam with the gutter on it
    for a in range(0, 47):
        posts = a in RIBS
        for side in ("north", "south", "west", "east"):
            at = (lambda y: (a, y, 0 if side == "north" else 46)) if side in ("north", "south") else (lambda y: (0 if side == "west" else 46, y, a))
            across = side in ("north", "south")
            post = a in (0, 11, 12, 20, 26, 34, 35, 46) or a in (6, 40) if across else posts
            if a in MIDDLE:
                d.set(*at(5), LIME if a in (21, 25) else WHITE)
                d.set(*at(6), WHITE if a in (21, 25) else "lime_stained_glass")
            else:
                d.set(*at(1), "foundation")
                for y in range(2, 7):
                    d.set(*at(y), WHITE if post else pane(*at(y)))
                if post and a not in (0, 46):
                    d.set(*at(2), LIME if a in (20, 26) else WHITE)
            d.set(*at(7), WHITE)
    for x in GUTTERS:
        d.box(x, 7, 0, x, 7, 46, "smooth_quartz")
    # Roofs
    for x in range(47):
        y = slope(x)
        if y is None:
            continue
        for z in range(47):
            if y == 12:
                d.set(x, 12, z, "smooth_quartz" if z in RIBS else pane(x, 12, z))
                d.set(x, 13, z, slab("smooth_quartz") if z in RIBS else None)
            elif z in RIBS:
                d.set(x, y, z, stairs("smooth_quartz", uphill(x)))
            else:
                d.set(x, y, z, pane(x, y, z))
        for z in (0, 46):                                            # Gables
            for up in range(8, min(y, 12)):
                d.set(x, up, z, WHITE if y == 12 and up == 8 else pane(x, up, z))
    for first in SPANS:                                              # Two leaves in the glass of every gable
        for z in (0, 46):
            for dx, y in ((0, 9), (0, 10), (-1, 10), (-1, 11)):
                d.set(first + 4 + dx, y, z, "lime_stained_glass")
                d.set(first + 5 - dx, y, z, "lime_stained_glass")
        d.box(first + 4, 11, 1, first + 5, 11, 45, slab("smooth_quartz", top=True))   # The beam that holds the ridge
    # Frames
    for z in RIBS[1:-1]:
        for x in (11, 12, 34, 35):
            d.set(x, 1, z, WHITE)
            d.box(x, 2, z, x, 5, z, BARS)
            d.set(x, 6, z, WHITE)
        for x, side in ((10, "west"), (13, "east"), (33, "west"), (36, "east")):
            d.set(x, 6, z, stairs("smooth_quartz", opposite(side), top=True))
        for x in (20, 26):
            d.box(x, 1, z, x, 6, z, WHITE)
            d.set(x, 5, z, LIME)
        d.box(21, 6, z, 25, 6, z, WHITE)
        d.set(21, 5, z, stairs("smooth_quartz", "west", top=True))
        d.set(25, 5, z, stairs("smooth_quartz", "east", top=True))
        for first in SPANS:
            d.box(first + 1, 8, z, first + 8, 8, z, chain("x"))
            d.box(first + 4, 7, z, first + 5, 7, z, LAMP)
            d.box(first + 4, 8, z, first + 5, 8, z, slab("smooth_stone"))
            d.box(first + 4, 9, z, first + 4, 10, z, chain())
            d.box(first + 5, 9, z, first + 5, 10, z, chain())
    # Vents under the ridge, on one side, some of them open
    for i, first in enumerate(SPANS):
        for low, high in zip(RIBS, RIBS[1:]):
            if chance(i, 1, low, seed + 5) < open_vents:
                flip = chance(i, 2, 0, seed) < 0.5
                a, b = (first + 3, first + 2) if flip else (first + 6, first + 7)
                for z in range(low + 1, high):
                    d.clear(a, 11, z, a, 11, z)
                    for c in (a, b):
                        d.set(c, 13, z, slab("smooth_quartz") if z in (low + 1, high - 1) else "iron_trapdoor[facing=north,half=bottom,open=false]")
                d.set(b, 12, low + 1, chain())
                d.set(b, 12, high - 1, chain())
    # Ladders to the gutters
    for x, z in ladders:
        south = 1 if z + 1 in RIBS else -1
        d.box(x, 1, z + south, x, 6, z + south, WHITE)
        d.set(x, 7, z, "air")
        d.clear(x, 1, z, x, 7, z)
        d.box(x, 1, z, x, 7, z, f"ladder[facing={'north' if south == 1 else 'south'}]")
        d.set(x, 3, z + south, LIME)


def sliding_doors(d, sides=("north", "south", "west", "east")):
    """The doors of the openings, pushed aside behind the glass."""
    for side in sides:
        inner = 1 if side in ("north", "west") else 45
        for a in range(18, 21):
            for y in range(1, 5):
                block = WHITE if y in (1, 4) else "lime_stained_glass_pane" if y == 3 else "white_stained_glass_pane"
                at = (a, y, inner) if side in ("north", "south") else (inner, y, a)
                if d.get(*at) is None:
                    d.set(*at, block)
        for a in range(18, 26):
            at = (a, 5, inner) if side in ("north", "south") else (inner, 5, a)
            if d.get(*at) is None:
                d.set(*at, slab("smooth_stone", top=True))


# ------------------------------------------------------------------------------------------------ Growing

CROPS = {"wheat": 7, "carrots": 7, "potatoes": 7, "beetroots": 3}


def crop(kind, ripe=1.0, seed=0, gaps=0.0):
    """Plants for a row, most of them about as old as each other. `ripe` of 1 is ready to pick."""
    def at(u, y, v):
        c = chance(u, y, v, seed)
        if c < gaps:
            return None
        top = CROPS.get(kind)
        if top is None:
            return kind
        age = top if ripe >= 1 else max(0, min(top, round(top * ripe + (c - 0.5) * top * 0.5)))
        return f"{kind}[age={age}]"
    return at


def soil_bed(q, u, v1, v2, plants, y=1, kerb=None):
    """Three wide: soil on both sides of a narrow channel. On layer 1 it is a raised bed with closed ends."""
    for a in (u, u + 2):
        q.box(a, y, v1, a, y, v2, SOIL)
        q.box(a, y + 1, v1 + 1, a, y + 1, v2 - 1, plants)
    q.box(u + 1, y, v1, u + 1, y, v2, "water")
    for v in (v1, v2):
        q.box(u, y, v, u + 2, y, v, kerb or "smooth_quartz")
    q.set(u + 1, y + 1, v1, "stone_button[face=floor,facing=north]")


def trough(q, u, v1, v2, height=5, seed=0, leaves=("azalea_leaves", "flowering_azalea_leaves"), gaps=0.12):
    """Plants led up along strings from a white trough to a wire under the roof."""
    q.box(u, 1, v1, u, 1, v2, lambda a, y, v: WHITE if v in (v1, v2) else "moss_block")
    for v in range(v1, v2 + 1):
        q.set(u, 6, v, chain("z"))
        if v in (v1, v2):
            q.box(u, 2, v, u, 5, v, BARS)
            continue
        top = 2 + round((height - 1) * (0.55 + 0.6 * chance(u, 9, v, seed)))
        for y in range(2, 6):
            c = chance(u, y, v, seed + 1)
            if y <= min(5, top) and c > gaps:
                q.set(u, y, v, (leaves[1] if c > 0.8 else leaves[0]) + "[persistent=true]")
            else:
                q.set(u, y, v, chain())


def bench(q, u1, u2, v1, v2, things, y=1, leg=3):
    """A steel table with a rim, on thin legs. `things(u, y, v)` says what stands on it."""
    for u in range(u1, u2 + 1):
        for v in range(v1, v2 + 1):
            q.set(u, y, v, slab("smooth_stone", top=True))
            if u in (u1, u2) and ((v - v1) % leg == 0 or v == v2):
                q.set(u, y, v, STEEL)
    q.box(u1, y + 1, v1, u2, y + 1, v2, things)


def track(q, u, v1, v2):
    for v in range(v1, v2 + 1):
        q.set(u, 1, v, "rail[shape=north_south]")


def trolley(q, u, v, load="barrel[facing=up]", length=2):
    """Stands on the track: a steel deck with crates and a push bar."""
    for n in range(length):
        q.set(u, 1, v + n, slab("polished_andesite", top=True) if n else "polished_andesite")
        q.set(u, 2, v + n, load if not callable(load) else load(n))
    q.set(u, 2, v + length, "iron_trapdoor[facing=south,half=bottom,open=true]")


def crate(d, x, y, z, colour="lime"):
    d.set(x, y, z, "lime_terracotta" if colour == "lime" else "birch_planks" if colour == "wood" else WHITE)


def sprinklers(q, u, v1, v2, y=7, step=4, drop=True):
    """A water pipe along a row with nozzles."""
    for v in range(v1, v2 + 1):
        if q.get(u, y, v) is None:
            q.set(u, y, v, chain("z"))
        if (v - v1) % step == step // 2 and drop and q.get(u, y - 1, v) is None:
            q.set(u, y - 1, v, "lightning_rod[facing=down]")


def heating(q):
    """Fat pipes along the outer walls."""
    for a in range(1, 20):
        q.set(1, 1, a, "andesite_wall")
    for a in range(2, 17):
        q.set(a, 1, 1, "andesite_wall")
    q.set(1, 1, 1, STEEL)
    q.set(1, 2, 1, STEEL)
    q.set(1, 3, 1, "lever[face=floor,facing=north]")


def valve(q, u, v, y=1):
    q.set(u, y, v, STEEL)
    q.set(u, y + 1, v, "andesite_wall")
    q.set(u, y + 2, v, "lime_terracotta")
