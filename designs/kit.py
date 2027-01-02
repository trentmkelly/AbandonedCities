"""Tools for drawing buildings block by block. See README.md for the rules and materials.

    from kit import Design, stairs, slab, log
    d = Design("fire_station", "Fire station")
    d.box(2, 1, 4, 25, 5, 20, "wall")
    ...
    d.save()

x runs from west to east, z from north to south, y up. The front of the plot is its south edge, the highest z.
Layer 0 is the ground itself: people stand on layer 1. Positions run from 0 to size - 1, and boxes include both corners.
"""
import json
import math
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCES = os.path.join(ROOT, "planner/src/main/resources/abandonedcities")

# Where the data of each world lies
WORLDS = {"overworld": "", "town": "town", "outpost": "outpost", "nether": "nether", "deep": "deep", "hidden": "hidden", "end": "end", "site": "site"}


def output(world):
    return os.path.join(RESOURCES, "builder", WORLDS[world], "designs")


SIDES = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
ORDER = ["north", "east", "south", "west"]
# Once around a pillar three blocks wide, clockwise from the south
WINDING = [(0, 2), (-1, 2), (-2, 2), (-2, 1), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (2, -1), (2, 0), (2, 1), (2, 2), (1, 2)]

# Every role, with the block that stands in for it when checking
ROLES = {
    "wall": "bricks", "accent": "stone_bricks", "trim": "stone_bricks", "trim_stairs": "stone_brick_stairs",
    "trim_slab": "stone_brick_slab", "trim_wall": "stone_brick_wall", "foundation": "stone_bricks",
    "roof": "deepslate_tiles", "roof_stairs": "deepslate_tile_stairs", "roof_slab": "deepslate_tile_slab",
    "flat_roof": "gravel", "floor": "oak_planks", "paving": "smooth_stone", "paving_2": "stone_bricks",
    "paving_slab": "smooth_stone_slab", "cobbles": "cobblestone", "cobbles_slab": "cobblestone_slab",
    "road": "gray_concrete", "grass": "grass_block", "wood": "oak_planks", "wood_beam": "stripped_oak_log",
}
WOODEN = ["stairs", "slab", "fence", "fence_gate", "door", "trapdoor", "button", "pressure_plate", "log", "leaves", "sign", "wall_sign",
          "hanging_sign", "wall_hanging_sign", "shelf"]
# Only in the End: a lamp that is dark until its part of the city is whole again
ROLES["lamp"] = "pearlescent_froglight"
ROLES.update({"wood_" + shape: "oak_" + shape for shape in WOODEN})

LOOT = ["home", "shop", "office", "warehouse", "medical", "armory", "tools", "books", "kitchen", "treasure"]
# The sunken city has its own
DEEP_LOOT = ["home", "workshop", "temple", "records", "armory", "vault"]
# And so does the hidden one
HIDDEN_LOOT = ["home", "workshop", "pantry", "temple", "records", "vault"]
# And the one in the End
END_LOOT = ["home", "workshop", "cargo", "hall", "records", "vault"]
# Real properties that the block's shape does not depend on, so that the game's own files do not list them
# Who can live in a design. Villagers also have a job, or none
LIFE = ["villager", "pillager", "vindicator", "iron_golem", "allay", "cat", "wolf", "chicken", "goat", "sheep", "pig", "cow", "rabbit", "parrot", "bee",
        "guardian", "elder_guardian", "drowned", "copper_golem", "shulker", "endermite"]
JOBS = ["none", "armorer", "butcher", "cartographer", "cleric", "farmer", "fisherman", "fletcher", "leatherworker", "librarian", "mason", "shepherd",
        "toolsmith", "weaponsmith"]

# What can be marked on a plot of a great site, for the mod to join up with its surroundings. Those in WALKED must be within reach on foot
MARKS = ["arrival", "road", "path", "tunnel", "switch", "wire", "rail", "pipe", "belt", "cable"]
WALKED = ["road", "path", "tunnel", "switch"]

UNSEEN = {"waterlogged", "persistent", "distance", "powered", "occupied", "note", "instrument", "triggered", "enabled", "signal_fire", "rotation", "has_book", "power", "moisture", "age", "stage", "lit"}


def split(block):
    """'oak_stairs[facing=north]' -> ('oak_stairs', {'facing': 'north'})"""
    name, _, state = block.partition("[")
    pairs = [pair.split("=") for pair in state.rstrip("]").split(",") if pair]
    if len(dict(pairs)) < len(pairs):
        raise ValueError(f"{block} sets a property twice, which the game refuses")
    return name, dict(pairs)


def join(name, state):
    return name + ("[" + ",".join(f"{k}={v}" for k, v in sorted(state.items())) + "]" if state else "")


def stairs(material, facing, top=False):
    """Stairs that go up towards `facing`: the tall half is on that side. `top` turns them upside down."""
    return join(material + "_stairs", {"facing": facing, "half": "top" if top else "bottom"})


def slab(material, top=False):
    return join(material + "_slab", {"type": "top" if top else "bottom"})


def log(material="wood_beam", axis="y"):
    """A beam or any other block with a direction: axis x, y or z."""
    return join(material, {"axis": axis})


def opposite(side):
    return ORDER[(ORDER.index(side) + 2) % 4]


def turned(block, turns):
    """The block after some clockwise quarter turns, seen from above."""
    name, state = split(block)
    result = {}
    for key, value in state.items():
        if key == "axis" and turns % 2:
            value = {"x": "z", "z": "x"}.get(value, value)
        elif key == "rotation":
            value = str((int(value) + 4 * turns) % 16)
        elif key == "shape" and name.endswith("rail"):
            value = turned_rail(value, {side: ORDER[(i + turns) % 4] for i, side in enumerate(ORDER)})
        else:
            key = ORDER[(ORDER.index(key) + turns) % 4] if key in SIDES else key
            value = ORDER[(ORDER.index(value) + turns) % 4] if value in SIDES else value
        result[key] = value
    return join(name, result)


def turned_rail(shape, move):
    """The shape of a rail after every side it names has moved."""
    if shape.startswith("ascending_"):
        return "ascending_" + move[shape[10:]]
    sides = {move[side] for side in shape.split("_")}
    return next(each for each in ("north_south", "east_west", "north_east", "north_west", "south_east", "south_west") if set(each.split("_")) == sides)


def mirrored(block, axis):
    """The block as seen in a mirror that swaps east and west (axis x) or north and south (axis z)."""
    swap = {"east": "west", "west": "east"} if axis == "x" else {"north": "south", "south": "north"}
    name, state = split(block)
    result = {}
    for key, value in state.items():
        if key == "hinge":
            value = "right" if value == "left" else "left"
        elif key == "rotation":
            value = str((-int(value) if axis == "x" else 8 - int(value)) % 16)
        elif key == "shape" and name.endswith("rail"):
            value = turned_rail(value, {side: swap.get(side, side) for side in ORDER})
        elif key == "shape":
            value = value.replace("left", "?").replace("right", "left").replace("?", "right")
        result[swap.get(key, key)] = swap.get(value, value)
    return join(name, result)


class Design:
    """A square plot, `size` blocks wide. Landmarks get their size from landmarks.json; monuments choose one. Whatever
    belongs in the Nether says so with `world="nether"`, what belongs in small towns with `world="town"`, and where people still live
    with `world="outpost"`, together with a type and a size. In the sunken city, `world="deep"`, whatever is not drawn is water. In the hidden city it says `world="hidden"`, and in the End
    `world="end"`. Parts of great sites say `world="site"` and choose a size. Only they can have a `cliff=(row, drop)`, where the land north of
    that row lies `drop` layers lower, and a `sea=row`, where whatever is not drawn north of that row, from layer 0 down, is water."""

    def __init__(self, id, name, type=None, size=None, entrance=None, monument=False, world="overworld", cliff=None, sea=0):
        self.id, self.name, self.monument, self.world = id, name, monument, world
        self.type = type or re.sub(r"_\d+$", "", id)
        if size is None:
            with open(os.path.join(RESOURCES, "planner", WORLDS[world], "landmarks.json")) as file:
                size = {each["id"]: each["size"] for each in json.load(file)}[self.type]
        self.size = size
        self.entrance = size // 2 if entrance is None else entrance
        self.blocks = {}
        if (cliff or sea) and world != "site":
            raise ValueError("Only great sites have cliffs and open sea")
        self.cliff, self.sea = cliff, size if sea is True else sea
        self.marks = []
        self.random = random.Random(id)

    # ---- Placing blocks. `block` may also be a function of x, y, z that returns a
    # block. None leaves whatever is there alone; use clear() to take it away.

    def set(self, x, y, z, block):
        if callable(block):
            block = block(x, y, z)
        if block is not None:
            self.blocks[int(x), int(y), int(z)] = block

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    def box(self, x1, y1, z1, x2, y2, z2, block):
        """A filled box, corners included."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    self.set(x, y, z, block)

    def walls(self, x1, y1, z1, x2, y2, z2, block):
        """The four upright sides of a box, without floor or ceiling."""
        self.box(x1, y1, z1, x2, y2, z1, block)
        self.box(x1, y1, z2, x2, y2, z2, block)
        self.box(x1, y1, z1, x1, y2, z2, block)
        self.box(x2, y1, z1, x2, y2, z2, block)

    def line(self, x1, y1, z1, x2, y2, z2, block):
        """Blocks along a straight line, slanted if need be."""
        steps = max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1), 1)
        for i in range(steps + 1):
            self.set(round(x1 + (x2 - x1) * i / steps), round(y1 + (y2 - y1) * i / steps), round(z1 + (z2 - z1) * i / steps), block)

    def clear(self, x1, y1, z1, x2, y2, z2):
        """Takes away whatever was drawn here."""
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    self.blocks.pop((x, y, z), None)

    def dig(self, x1, y1, z1, x2, y2, z2):
        """Empty space at or below ground level. Without this, anything undrawn down there is earth. Under the sea it fills with water."""
        self.box(x1, y1, z1, x2, y2, z2, "water" if self.world == "deep" else "air")

    def dry(self, x1, y1, z1, x2, y2, z2):
        """Trapped air, in the sunken city only. Every side and the ceiling must be sealed with full blocks, glass or doors; the way in is
        water below it, or a door. Draw it before the furniture."""
        self.box(x1, y1, z1, x2, y2, z2, "air")

    def cylinder(self, cx, y1, cz, radius, y2, block, hollow=False, inner=None):
        """An upright cylinder. Centres and radii may be fractions: 10.5 is the edge between blocks 10 and 11, and a
        centre at 10 is the middle of block 10. `hollow` leaves only the shell, or everything outside `inner`."""
        inside = inner if inner is not None else radius - 1 if hollow else -1
        for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
            for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
                distance = math.hypot(x - cx, z - cz)
                if distance <= radius + 0.01 and distance > inside:
                    for y in range(y1, y2 + 1):
                        self.set(x, y, z, block)

    def dome(self, cx, y, cz, radius, block, height=None, hollow=True):
        """Half an ellipsoid standing on layer y. A shell one block thick unless told otherwise."""
        height = height or radius
        inside = {}
        for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
            for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
                for up in range(0, math.ceil(height) + 1):
                    if ((x - cx) / (radius + 0.3)) ** 2 + ((z - cz) / (radius + 0.3)) ** 2 + (up / (height + 0.3)) ** 2 <= 1:
                        inside[x, up, z] = True
        for x, up, z in inside:
            beside = [(x + 1, up, z), (x - 1, up, z), (x, up, z + 1), (x, up, z - 1), (x, up + 1, z)]
            if not hollow or any(each not in inside for each in beside):
                self.set(x, y + up, z, block)

    # ---- Parts of buildings

    def gable_roof(self, x1, z1, x2, z2, y, ridge="x", material="roof", gable="wall", steep=False):
        """A pitched roof over this rectangle, its eaves on layer y, with gable walls at both ends. The ridge runs along
        x or z. Include any overhang in the rectangle; the gables are drawn one block in from the ends if `gable` is
        given. `steep` rises two layers per block. Returns the layer of the ridge."""
        across = (z1, z2) if ridge == "x" else (x1, x2)
        along = (x1, x2) if ridge == "x" else (z1, z2)
        low, high = ("south", "north") if ridge == "x" else ("east", "west")
        put = (lambda a, h, c, b: self.set(a, h, c, b)) if ridge == "x" else (lambda a, h, c, b: self.set(c, h, a, b))
        half = (across[1] - across[0]) // 2
        width = across[1] - across[0] + 1
        rise = 2 if steep else 1
        top = y
        for i in range(half + 1):
            a, b = across[0] + i, across[1] - i
            for n in range(along[0], along[1] + 1):
                if a == b:
                    put(n, y + i * rise, a, slab(material))
                    top = y + i * rise
                else:
                    for up in range(rise):
                        put(n, y + i * rise + up, a, material if up < rise - 1 else stairs(material, low))
                        put(n, y + i * rise + up, b, material if up < rise - 1 else stairs(material, high))
                    top = y + i * rise + rise - 1
            if gable:
                for n in (along[0] + 1, along[1] - 1):
                    for c in range(a + 1, b):
                        for up in range(rise):
                            put(n, y + i * rise + up, c, gable)
        return top

    def hip_roof(self, x1, z1, x2, z2, y, material="roof", height=None):
        """A roof that slopes in from all four sides. With `height` it stops there and is flat on top. Returns the top layer."""
        i = 0
        while x1 + i <= x2 - i and z1 + i <= z2 - i and (height is None or i < height):
            a, b, c, e = x1 + i, z1 + i, x2 - i, z2 - i
            if a == c or b == e:
                self.box(a, y + i, b, c, y + i, e, slab(material))
                return y + i
            self.box(a, y + i, b, c, y + i, b, stairs(material, "south"))
            self.box(a, y + i, e, c, y + i, e, stairs(material, "north"))
            self.box(a, y + i, b, a, y + i, e, stairs(material, "east"))
            self.box(c, y + i, b, c, y + i, e, stairs(material, "west"))
            for x, z, s in ((a, b, "south"), (c, b, "south"), (a, e, "north"), (c, e, "north")):
                self.set(x, y + i, z, stairs(material, s))
            i += 1
        if x1 + i <= x2 - i and z1 + i <= z2 - i:
            self.box(x1 + i, y + i, z1 + i, x2 - i, y + i, z2 - i, slab(material))
        return y + i

    def flight(self, x, y, z, facing, rise, width=1, material="wood", under="wood"):
        """A straight flight of stairs. The first step is at x, y, z and it climbs `rise` layers towards `facing`; the
        next steps lie that way. For width > 1 it spreads clockwise, to the right as you climb. Whatever was above the
        steps is opened up, four blocks high, so floors get their stairwell. `under` fills the block under each step,
        or None. To reach a floor drawn at layer f (stand on f + 1) from one at layer y - 1, rise = f - y + 1."""
        dx, dz = SIDES[facing]
        wx, wz = SIDES[ORDER[(ORDER.index(facing) + 1) % 4]]
        for w in range(width):
            for i in range(rise):
                px, pz = x + dx * i + wx * w, z + dz * i + wz * w
                for up in range(1, 5):
                    self.blocks.pop((px, y + i + up, pz), None)
                self.set(px, y + i, pz, stairs(material, facing))
                if under and i > 0:
                    self.set(px, y + i - 1, pz, under)

    def door(self, x, y, z, facing, material="wood", hinge="left", open=False):
        """A door two blocks high. `facing` is the way you look when you walk in from outside."""
        for up, half in ((0, "lower"), (1, "upper")):
            self.set(x, y + up, z, join(material + "_door", {"facing": facing, "half": half, "hinge": hinge, "open": str(open).lower()}))

    def bed(self, x, y, z, facing, colour="white"):
        """A bed with its foot at x, y, z and its head one block further towards `facing`."""
        dx, dz = SIDES[facing]
        self.set(x, y, z, join(colour + "_bed", {"facing": facing, "part": "foot"}))
        self.set(x + dx, y, z + dz, join(colour + "_bed", {"facing": facing, "part": "head"}))

    def loot(self, x, y, z, table, facing="south"):
        """A chest that opens towards `facing`. Tables: home, shop, office, warehouse, medical, armory, tools, books,
        kitchen, treasure. In the sunken city: see DEEP_LOOT, in the hidden one: see HIDDEN_LOOT, in the End: see END_LOOT."""
        tables = {"deep": DEEP_LOOT, "hidden": HIDDEN_LOOT, "end": END_LOOT}.get(self.world, LOOT)
        if table not in tables:
            raise ValueError(f"No loot table called {table}; there are {tables}")
        self.set(x, y, z, f"loot:{self.world + '/' if self.world in ('deep', 'hidden', 'end') else ''}{table}[facing={facing}]")

    def life(self, x, y, z, kind, job="none"):
        """Somebody who lives here and stands on this spot when the place is first found. Keep it clear. For a job, place its block nearby
        (a composter for a farmer, a loom for a shepherd...), and give every villager a bed. Kinds: see LIFE, jobs: see JOBS."""
        if kind not in LIFE or job not in JOBS:
            raise ValueError(f"No {kind} with job {job}; there are {LIFE} and {JOBS}")
        self.set(x, y, z, f"life:{kind}:{job}")

    def socket(self, x, y, z, number):
        """A holder for one of the crystals that keep the sun of the hidden city alight. Only its temple has them, numbered from 0 to 6."""
        self.set(x, y, z, f"socket:{number}")

    def mark(self, x, y, z, kind, facing=None, number=0):
        """Remembers a place where the mod will join something on, in great sites only. It draws nothing. `facing` is the way out of the plot.
        Kinds: see MARKS. For those people walk through, y is the layer their feet are in."""
        if self.world != "site" or kind not in MARKS or facing not in (None, *SIDES):
            raise ValueError(f"No mark {kind} facing {facing}; there are {MARKS}, in great sites only")
        self.marks.append({"kind": kind, "x": x, "y": y, "z": z, "facing": facing, "number": number})

    def arrival(self, x, y, z):
        """Where people come in, if not from the south edge at `entrance`: their feet are in this block. The check walks from here."""
        self.mark(x, y, z, "arrival")

    def stairwell(self, top, core="accent", step="trim"):
        """The winding stairs of a building that hangs below an island: five wide, around the middle of the plot, from layer 0 up to layer `top`,
        which must be the highest one of the design. The mod goes on with them through the rock up to the street. Once round is eight layers,
        so floors on layers 0, 8 and 16 are left and entered on the south side. Call it last: it clears its way."""
        cx = cz = self.size // 2
        for y in range(0, top + 1):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    self.set(cx + dx, y, cz + dz, core if max(abs(dx), abs(dz)) < 2 else "air")
            if y % 4 == 2:
                self.set(cx, y, cz + 1, "lamp")
                self.set(cx, y, cz - 1, "lamp")
        for j in range(0, top * 2 + 1):
            dx, dz = WINDING[j % 16]
            self.set(cx + dx, (j + 1) // 2, cz + dz, step if j % 2 == 0 else slab(step))
        # Nobody falls out at the bottom
        for dx, dz in WINDING:
            if (dx, dz) != WINDING[0]:
                self.set(cx + dx, 0, cz + dz, step)

    def tree(self, x, y, z, height=5, radius=2.3, leaves="wood_leaves", trunk="wood_log"):
        """A small round tree whose trunk starts at x, y, z."""
        for lx in range(-3, 4):
            for ly in range(-2, 4):
                for lz in range(-3, 4):
                    if math.sqrt(lx * lx + ly * ly * 1.4 + lz * lz) <= radius + self.random.random() * 0.5 and 0 <= x + lx < self.size and 0 <= z + lz < self.size and self.get(x + lx, y + height + ly - 1, z + lz) is None:
                        self.set(x + lx, y + height + ly - 1, z + lz, leaves + "[persistent=true]")
        for up in range(height):
            self.set(x, y + up, z, trunk)

    # ---- Copying

    def mirror(self, axis="x"):
        """Copies the west half onto the east half (axis x) or the north half onto the south half (axis z)."""
        last = self.size - 1
        i = 0 if axis == "x" else 2
        half = {at: block for at, block in self.blocks.items() if at[i] <= last - at[i]}
        self.blocks = dict(half)
        for (x, y, z), block in half.items():
            self.blocks[(last - x, y, z) if axis == "x" else (x, y, last - z)] = mirrored(block, axis)

    def copy(self, x1, y1, z1, x2, y2, z2):
        """Everything in this box, to paste elsewhere."""
        return {(x - x1, y - y1, z - z1): block for (x, y, z), block in self.blocks.items() if x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2}

    def paste(self, part, x, y, z, turns=0, mirror=None):
        """Puts a copy with its lowest corner here, after some clockwise quarter turns and perhaps mirrored along x or z."""
        width = max(at[0] for at in part) + 1
        depth = max(at[2] for at in part) + 1
        for (px, py, pz), block in part.items():
            if block is None:
                continue
            if mirror:
                px, pz = (width - 1 - px, pz) if mirror == "x" else (px, depth - 1 - pz)
                block = mirrored(block, mirror)
            w, l = width, depth
            for _ in range(turns % 4):
                px, pz, w, l = l - 1 - pz, px, l, w
            self.set(x + px, y + py, z + pz, turned(block, turns % 4))

    # ---- Finishing

    def connect(self):
        """Joins fences, walls, panes and bars to their neighbours and rounds the corners of stairs, as the game does."""
        for at, block in list(self.blocks.items()):
            name, state = split(block)
            kind = family(name)
            if kind in ("fence", "pane", "wall") and not any(side in state for side in SIDES):
                for side, (dx, dz) in SIDES.items():
                    joined = self._joins(kind, at, dx, dz)
                    above = kind == "wall" and self._joins("wall", (at[0], at[1] + 1, at[2]), 0, 0)
                    state[side] = ("tall" if above else "low") if joined and kind == "wall" else str(joined).lower() if kind != "wall" else "none"
                if kind == "wall":
                    linked = [side for side in SIDES if state[side] != "none"]
                    straight = sorted(linked) in (["north", "south"], ["east", "west"])
                    state["up"] = str(not straight or self.get(at[0], at[1] + 1, at[2]) is not None).lower()
                self.blocks[at] = join(name, state)
            elif kind == "stairs" and "shape" not in state and state.get("facing") in SIDES:
                shape = self._bend(at, state)
                if shape != "straight":
                    self.blocks[at] = join(name, {**state, "shape": shape})

    def _joins(self, kind, at, dx, dz):
        block = self.get(at[0] + dx, at[1], at[2] + dz)
        if block is None:
            return False
        other = family(split(block)[0])
        if other == "gate":
            return kind != "pane"
        return other == "full" or other == kind or {kind, other} == {"pane", "wall"}

    def _bend(self, at, state):
        facing, half = state["facing"], state.get("half", "bottom")

        def beside(side):
            dx, dz = SIDES[side]
            block = self.get(at[0] + dx, at[1], at[2] + dz)
            name, other = split(block) if block else ("", {})
            return other.get("facing") if family(name) == "stairs" and other.get("half", "bottom") == half else None

        left = ORDER[(ORDER.index(facing) + 3) % 4]
        behind = beside(facing)
        if behind and SIDES[behind][0] * SIDES[facing][0] + SIDES[behind][1] * SIDES[facing][1] == 0 and beside(opposite(behind)) != facing:
            return "outer_left" if behind == left else "outer_right"
        front = beside(opposite(facing))
        if front and SIDES[front][0] * SIDES[facing][0] + SIDES[front][1] * SIDES[facing][1] == 0 and beside(front) != facing:
            return "inner_left" if front == left else "inner_right"
        return "straight"

    def is_wet(self, at):
        """True for water, whether it is alone or shares its place with something."""
        block = self.get(*at)
        return (at[1] <= 0 and at[2] < self.sea if self.world == "site" else at[1] > 0) if block is None else block == "water" or "waterlogged=true" in block

    def soak(self):
        """Lets water into every stair, slab, fence and the like that it can reach."""
        deep = lambda at: self.world == "deep" or at[1] <= 0
        queue = [at for at, block in self.blocks.items() if deep(at) and HOLDS_WATER.search(split(block)[0]) and any(self.is_wet(beside) for beside in neighbours(at))]
        while queue:
            at = queue.pop()
            name, state = split(self.blocks[at])
            if state.get("waterlogged") == "true":
                continue
            self.blocks[at] = join(name, {**state, "waterlogged": "true"})
            queue += [beside for beside in neighbours(at) if beside in self.blocks and deep(beside) and HOLDS_WATER.search(split(self.blocks[beside])[0])]

    def hold(self):
        """Takes away what hangs from nothing, because the game would drop it sooner or later. Leaves do not hold vines, but moss does."""
        gone = 0
        for x, y, z in sorted(self.blocks, key=lambda at: -at[1]):
            name, state = split(self.blocks[x, y, z])
            vine = name in ("cave_vines", "cave_vines_plant", "hanging_roots", "spore_blossom")
            if not vine and not (name.endswith("lantern") and state.get("hanging") == "true"):
                continue
            above, its = split(self.blocks.get((x, y + 1, z), "air"))
            if above.startswith("cave_vines"):
                continue
            if above.endswith("leaves"):
                self.blocks[x, y + 1, z] = "moss_block"
            elif above == "air" or above.endswith("carpet") or its.get("type") == "top" or vine and (its.get("half") == "top" or above.endswith("trapdoor")):
                del self.blocks[x, y, z]
                gone += 1
        if gone:
            print(f"{gone} blocks hung from nothing and were taken away")

    def save(self):
        """Finishes, checks and writes the design. Prints everything that looks wrong."""
        # Under the sea it is air that needs drawing
        empty = "water" if self.world == "deep" else "air"
        self.blocks = {at: block for at, block in self.blocks.items() if block != empty or at[1] <= 0}
        self.connect()
        if self.world in ("hidden", "end", "site"):
            self.hold()
        if self.world == "deep" or self.sea:
            self.soak()
        from check import check
        errors = check(self)
        if errors:
            print("NOT SAVED: fix the errors above")
            sys.exit(1)
        low = min(0, min(y for _, y, _ in self.blocks))
        high = max(y for _, y, _ in self.blocks)
        names = sorted(set(self.blocks.values()))
        numbers = {name: i + 1 for i, name in enumerate(names)}
        runs = []
        for y in range(low, high + 1):
            for z in range(self.size):
                for x in range(self.size):
                    number = numbers.get(self.blocks.get((x, y, z)), 0)
                    if runs and runs[-1][0] == number:
                        runs[-1][1] += 1
                    else:
                        runs.append([number, 1])
        drawing = {"name": self.name, "type": self.type, "size": self.size, "bottom": low, "height": high - low + 1, "entrance": self.entrance,
                   "blocks": names, "cells": " ".join(str(n) if r == 1 else f"{n}*{r}" for n, r in runs)}
        drawing.update({key: value for key, value in (("cliff", self.cliff), ("sea", self.sea), ("marks", self.marks)) if value})
        os.makedirs(output(self.world), exist_ok=True)
        path = os.path.join(output(self.world), self.id + ".json")
        with open(path, "w") as file:
            json.dump(drawing, file, separators=(",", ":"))
            file.write("\n")
        write_index(self.world)
        print(f"Saved {self.id}: {len(self.blocks)} blocks, layers {low} to {high}, {os.path.getsize(path) // 1024} KB")


def write_index(world):
    """Lists every design, because the game cannot look into its own jar."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), WORLDS[world])
    index = {kind: sorted(name[:-3] for name in (os.listdir(os.path.join(here, kind)) if os.path.isdir(os.path.join(here, kind)) else [])
                          if name.endswith(".py") and os.path.exists(os.path.join(output(world), name[:-3] + ".json"))) for kind in ("landmarks", "monuments")}
    path = os.path.join(output(world), "index.json")
    with open(f"{path}.{os.getpid()}", "w") as file:
        json.dump(index, file, indent=2)
        file.write("\n")
    os.replace(f"{path}.{os.getpid()}", path)


def neighbours(at):
    x, y, z = at
    return (x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)


# Blocks that share their place with water. Doors, gates, beds and carpets do not
HOLDS_WATER = re.compile(r"_stairs$|_slab$|_fence$|_wall$|_pane$|_bars$|^iron_bars$|(?<!sea_)lantern$|_chain$|^ladder$|_trapdoor$|_sign$|^lightning_rod$|_lightning_rod$|rail$|^sea_pickle$"
                         r"|_coral$|_coral_fan$|_amethyst_bud$|_cluster$|candle$|campfire$|^conduit$|^loot:|chest$|leaves$|_grate$|^scaffolding$|^pointed_dripstone$|^decorated_pot$|_shelf$|^heavy_core$")
THIN = re.compile(r"_pane$|^iron_bars$|_bars$")
NOT_FULL = re.compile(r"^(air|water|lava|snow|hopper|cauldron|composter|lectern|stonecutter|grindstone|brewing_stand|enchanting_table|dirt_path|fern|bush|cobweb"
                      r"|decorated_pot|bell|scaffolding|conduit|cake|lever|tripwire_hook|end_rod|heavy_core|moss_carpet|pointed_dripstone|bamboo|cactus|sugar_cane|large_fern)$"
                      r"|anvil$|chest$|^loot:|^life:|_slab$|_stairs$|_carpet$|_door$|_trapdoor$|_bed$|_plate$|_button$|_grass$|_sign$|_head$|_skull$|_rod$|_shelf$|_banner$"
                      r"|candle$|(?<!sea_)lantern$|^flower_pot$|^potted_|ladder$|torch$|rail$|vine$|campfire$|leaf_litter|_bush$|_sapling$|_tulip$|_mushroom$|_chain$|leaves$"
                      r"|_amethyst_bud$|_cluster$|_coral$|_coral_fan$|^(dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|lilac|peony|wildflowers|repeater|comparator|redstone_wire|sea_pickle|turtle_egg)$")


def family(name):
    """How a block meets its neighbours: fence, gate, pane, wall, stairs, full or other."""
    if name.endswith("_fence"):
        return "fence"
    if name.endswith("_fence_gate"):
        return "gate"
    if THIN.search(name):
        return "pane"
    if name.endswith("_wall"):
        return "wall"
    if name.endswith("_stairs"):
        return "stairs"
    return "other" if NOT_FULL.search(name) else "full"
