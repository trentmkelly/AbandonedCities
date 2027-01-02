"""What the designs of the old amusement park share: its pink and yellow, the star with a face, tents, lamps, benches."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, WINDING, log, opposite, slab, stairs, split

PINK, YELLOW, WHITE, BLACK = "pink_concrete", "yellow_concrete", "white_concrete", "black_concrete"
LAMP = "redstone_lamp"
BARS = "iron_bars"
CHAIN = "iron_chain[axis=y]"
RAINBOW = ["red", "orange", "yellow", "lime", "light_blue", "blue", "purple", "pink"]
STAR = ["....Y....",
        "....Y....",
        "...YYY...",
        "YYYYYYYYY",
        ".YYKYKYY.",
        "..YYYYY..",
        ".YYWWWYY.",
        ".YYYYYYY.",
        "YYY...YYY"]
INK = {"Y": YELLOW, "K": BLACK, "W": "red_concrete", "P": PINK}


def trap(facing, half="bottom", open=False, kind="wood"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def polar(cx, cz, radius):
    """Every column within `radius`, with its distance and its angle: 0 is east, 90 south, 180 west, 270 north."""
    for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1):
        for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1):
            r = math.hypot(x - cx, z - cz)
            if r <= radius:
                yield x, z, r, math.degrees(math.atan2(z - cz, x - cx)) % 360


def ring(d, cx, y, cz, inner, outer, block):
    for x, z, r, _ in polar(cx, cz, outer):
        if r > inner:
            d.set(x, y, z, block)


def cone(d, cx, y, cz, radius, height, colours, sectors, bend=1.0, turn=0.0, lean=(0, 0), hollow=True):
    """A striped pointed roof with its edge on layer y. `bend` above 1 makes it sag like a tent, `lean` pushes its tip sideways."""
    def width(h):
        return radius * (1 - h / (height + 0.6)) ** bend
    for h in range(height + 1):
        ox, oz = lean[0] * (h / height) ** 2, lean[1] * (h / height) ** 2
        r0, above = width(h), width(h + 1) if h < height else 0
        for x, z, r, angle in polar(round(cx + ox), round(cz + oz), max(r0, 0.5)):
            if not hollow or r > above - 1.1:
                d.set(x, y + h, z, colours[int(((angle + turn) % 360) / 360 * sectors) % len(colours)])
    return y + height


def spiral(d, cx, y, cz, loops=8, start=0, mirror=False, core="accent", step="trim"):
    """Winding stairs in a space five wide, from floor layer y up to layer y + loops (at most 8 for each turn). `start` is an index into WINDING
    where they begin. Returns the place where they end."""
    for j in range(loops * 2 + 1):
        dx, dz = WINDING[(start + j) % 16]
        dx = -dx if mirror else dx
        h = y + (j + 1) // 2
        for up in range(1, 4):
            if h + up > y:
                d.blocks.pop((cx + dx, h + up, cz + dz), None)
        d.set(cx + dx, h, cz + dz, step if j % 2 == 0 else slab(step))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            d.box(cx + a, y + 1, cz + b, cx + a, y + loops - 1, cz + b, core if a == 0 or b == 0 else core)
    return cx + dx, y + loops, cz + dz


def sign(d, put, cx, cy, rows=STAR, ink=INK):
    """Draws rows of letters on any plane: put(across, up, block)."""
    for i, row in enumerate(rows):
        for j, letter in enumerate(row):
            if letter in ink:
                put(cx - len(row) // 2 + j, cy + len(rows) // 2 - i, ink[letter])


def in_star(x, y, radius, inner=0.45):
    """Is this point in a star standing on two feet, its tip at y = radius?"""
    r, a = math.hypot(x, y), (math.degrees(math.atan2(x, y)) % 72 + 72) % 72
    a = math.radians(min(a, 72 - a))
    # The edge runs from the tip (radius, 0) to the notch (inner * radius, 36 degrees)
    n = math.radians(36)
    px, py = radius, 0.0
    qx, qy = inner * radius * math.cos(n), inner * radius * math.sin(n)
    sx, sy = r * math.cos(a), r * math.sin(a)
    return (qx - px) * (sy - py) - (qy - py) * (sx - px) >= -1e-6


def lamp_post(d, x, z, y=1, colours=(PINK, YELLOW), height=4):
    d.set(x, y, z, "trim_wall")
    d.box(x, y + 1, z, x, y + height - 1, z, "dark_oak_fence")
    d.set(x, y + height, z, LAMP)
    d.set(x, y + height + 1, z, slab("dark_oak"))


def bench(d, x, z, facing, length=3, y=1, wood="wood"):
    """A seat whose back is on the side away from `facing`, spreading along the other axis."""
    dx, dz = SIDES[facing]
    for i in range(length):
        d.set(x + (i if dz else 0), y, z + (i if dx else 0), stairs(wood, opposite(facing)))


def table(d, x, y, z, top="dark_oak_pressure_plate", leg="wood_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)


def balloon(d, x, y, z, colour, rope=0, big=False, kind="_concrete"):
    """A balloon whose lowest block is at x, y, z, with `rope` links of chain below it."""
    for h in range(rope):
        d.set(x, y - 1 - h, z, CHAIN)
    if not big:
        d.set(x, y, z, colour + kind)
        return
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dy in range(0, 4):
                if abs(dx) + abs(dz) < 2 and 0 < dy < 4 or abs(dx) + abs(dz) == 2 and dy == 2 or not dx and not dz:
                    d.set(x + dx, y + dy, z + dz, colour + kind)
