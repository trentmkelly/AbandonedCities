"""What the small platform, the supply ship and the pier have in common: the company's crates, containers, pipe and furniture.
Draws nothing by itself. `d` is always the design to draw into."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, log, opposite, slab, stairs

WHITE, PALE, GREY, BLACK = "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
RED = "red_concrete"
STEEL = "polished_deepslate"
LAMP = "redstone_lamp"
BARS = "iron_bars"
PANE = "glass_pane"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
LID = "smooth_quartz_slab[type=bottom]"
# Red and white rings with a dot: the company's sign in one block
SIGN = "target"
PIPE = "polished_basalt"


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


def ladder(d, x, y1, y2, z, facing, back=None):
    d.box(x, y1, z, x, y2, z, f"ladder[facing={facing}]")
    if back:
        dx, dz = SIDES[facing]
        d.box(x - dx, y1, z - dz, x - dx, y2, z - dz, back)


def edge(cells):
    """The cells of a deck that have nothing beside them."""
    cells = set(cells)
    return [(x, z) for x, z in cells if any((x + a, z + b) not in cells for a, b in SIDES.values())]


def rect(x1, z1, x2, z2):
    return {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}


def rail(d, cells, y, gaps=(), block=BARS, post=None, every=4):
    """A railing round a deck whose floor lies on layer y. No railing in the gaps or where something stands already."""
    for x, z in edge(cells):
        if (x, z) in gaps or d.get(x, y + 1, z) is not None:
            continue
        d.set(x, y + 1, z, post if post and (x + z) % every == 0 else block)


def ring(put, a, y, block, dot=None):
    """The sign, five by five, its lowest left corner at a, y. put(along, layer, block)."""
    for row, line in enumerate((".###.", "#...#", "#.o.#", "#...#", ".###.")):
        for i, char in enumerate(line):
            if char != ".":
                put(a + i, y + 4 - row, block if char == "#" else dot or block)


def crate(d, x, y, z, high=1, lid=True):
    """The company's crate, two by two: red, with a white lid."""
    d.box(x, y, z, x + 1, y + high - 1, z + 1, RED)
    if lid:
        d.box(x, y + high, z, x + 1, y + high, z + 1, LID)


def box_crate(d, x, y, z):
    """A white one with the sign on all sides, three by three, and a red cap."""
    for a in range(3):
        for b in range(3):
            for h in range(3):
                corner = (a in (0, 2)) + (b in (0, 2)) + (h in (0, 2))
                d.set(x + a, y + h, z + b, RED if corner >= 2 else SIGN if (a == 1 or b == 1) and h == 1 else WHITE)


def container(d, x, y, z, axis="z", colour=RED, second=None, length=6, doors="high", open=False, trim=WHITE):
    """A container, three wide and three high. Its doors are at the low or the high end of the axis. `open` ones can be entered."""
    second = second or colour
    for i in range(length):
        for w in range(3):
            for h in range(3):
                px, pz = (x + w, z + i) if axis == "z" else (x + i, z + w)
                end = i in (0, length - 1)
                side = w in (0, 2)
                block = trim if end and side else colour if i % 2 else second
                if open and w == 1 and h < 2 and (i < length - 1 if doors == "low" else i > 0):
                    continue
                d.set(px, y + h, pz, block)
    if open:
        return
    i = -1 if doors == "low" else length
    facing = {("z", "low"): "north", ("z", "high"): "south", ("x", "low"): "west", ("x", "high"): "east"}[axis, doors]
    for h in range(2):
        px, pz = (x + 1, z + i) if axis == "z" else (x + i, z + 1)
        if d.get(px, y + h, pz) is None:
            d.set(px, y + h, pz, flap("iron", facing))


def pipes(d, x, y, z, length, wide, axis="z", block=PIPE, rows=None, posts=True):
    """A stack of pipe, one layer on the other, narrowing upwards, between posts."""
    rows = rows or wide
    for h in range(rows):
        for w in range(wide):
            if w < h / 2 or w > wide - 1 - h / 2:
                continue
            for i in range(length):
                px, pz = (x + w, z + i) if axis == "z" else (x + i, z + w)
                d.set(px, y + h, pz, f"{block}[axis={axis}]")
    if posts:
        for i in (1, length - 2):
            for w in (-1, wide):
                px, pz = (x + w, z + i) if axis == "z" else (x + i, z + w)
                if d.get(px, y, pz) is None:
                    d.box(px, y, pz, px, y + min(rows, 2) - 1, pz, "polished_blackstone_wall")


def big_pipe(d, x, y, z, length, axis="z", block=PIPE, colour=None):
    """A pipe three blocks thick that one can look through."""
    for i in range(length):
        for a in range(3):
            for h in range(3):
                if a == h == 1 or a != 1 and h != 1:
                    continue
                px, pz = (x + a, z + i) if axis == "z" else (x + i, z + a)
                d.set(px, y + h, pz, colour if colour and i in (0, length - 1) else f"{block}[axis={axis}]")


def tube(d, x1, y1, z1, x2, y2, z2, block, radius=1):
    """A round steel tube between two points, five blocks in section."""
    steps = max(abs(y2 - y1), abs(x2 - x1), abs(z2 - z1), 1)
    for i in range(steps + 1):
        t = i / steps
        x, y, z = round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t), round(z1 + (z2 - z1) * t)
        for a in range(-radius, radius + 1):
            for b in range(-radius, radius + 1):
                if abs(a) + abs(b) <= radius:
                    d.set(x + a, y, z + b, block(x + a, y, z + b) if callable(block) else block)


def chair(d, x, y, z, facing, material="spruce"):
    """Somebody on it looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(d, x, y, z, top="spruce_pressure_plate", leg="spruce_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)


def bunk(d, x, y, z, facing, colours, frame="spruce"):
    """Two beds, one above the other; foot at x, z. The upper one is two layers higher."""
    dx, dz = SIDES[facing]
    d.bed(x, y, z, facing, colours[0])
    d.box(x, y + 1, z, x + dx, y + 1, z + dz, slab(frame, top=True))
    d.bed(x, y + 2, z, facing, colours[1])


def deckchair(d, x, y, z, facing, seat="mangrove", back="birch"):
    """Three blocks long: a stool for the feet at x, z, the seat, and a back that leans. Whoever lies in it looks towards `facing`."""
    dx, dz = SIDES[opposite(facing)]
    d.set(x, y, z, flap(seat, "north", open=False))
    d.set(x + dx, y, z + dz, slab(back))
    d.set(x + 2 * dx, y, z + 2 * dz, stairs(seat, opposite(facing)))


def lamp_post(d, x, y, z, height=4, post="polished_blackstone_wall"):
    d.box(x, y, z, x, y + height - 1, z, post)
    d.set(x, y + height, z, LAMP)
    d.set(x, y + height + 1, z, "polished_blackstone_slab[type=bottom]")


def valve(d, x, y, z, colour="red"):
    """A wellhead: a stack of valves with wheels on its sides."""
    d.set(x, y, z, STEEL)
    d.set(x, y + 1, z, colour + "_concrete")
    d.set(x, y + 2, z, "polished_blackstone_wall")
    d.set(x, y + 3, z, flap("iron", "north", open=False))
