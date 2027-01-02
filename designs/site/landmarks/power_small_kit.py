"""What the small buildings of the power station share: pumping house, main gate and visitor centre. Light blue and white, three rising bars."""
import math

from kit import ORDER, SIDES, log, opposite, slab, stairs

BLUE, WHITE, PALE, GREY, BLACK = "light_blue_concrete", "white_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
STEEL, BARS, GLASS, LAMP = "polished_deepslate", "iron_bars", "glass_pane", "redstone_lamp"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def trap(facing, half="bottom", open=True, kind="iron"):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


def checker(one, two, size=1):
    return lambda x, y, z: one if (x // size + z // size) % 2 else two


def face(d, side, plane):
    """A pen for one façade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]

    def put(a, y, out, block):
        at = plane + (dx or dz) * out
        if 0 <= at < d.size:                                # what would stand out over the edge of the plot is left away
            d.set(*((at, y, a) if dx else (a, y, at)), block)
    return put


def window(d, side, plane, a1, a2, y1, y2, sill=True, every=4):
    """Panes with a steel bar now and then, a lintel and a sill that stand out."""
    put = face(d, side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, BARS if (y - y1) % every == every - 1 and y < y2 else GLASS)
        put(a, y2 + 1, 0, "trim")
        put(a, y2 + 1, 1, stairs("trim", opposite(side), top=True))
        if sill:
            put(a, y1 - 1, 0, "trim")
            put(a, y1 - 1, 1, slab("trim", top=True))


def sign(d, side, plane, a, y, out=0, scale=1, back=WHITE):
    """Three rising bars, light blue on white, seven wide and six high (times the scale). `a` is the lower end seen along the wall; the bars rise
    to the right of whoever reads them."""
    put = face(d, side, plane)
    flip = side in ("north", "east")
    w = 5 * scale + 2
    for i in range(w):
        for h in range(4 * scale + 2):
            bar = (i - 1) // scale
            on = 1 <= i < w - 1 and bar % 2 == 0 and 1 <= h <= scale * (2 + bar // 2)
            put(a + (w - 1 - i if flip else i), y + h, out, BLUE if on else back)


def lamp_post(d, x, z, height=5, arm=None):
    d.set(x, 1, z, STEEL)
    d.box(x, 2, z, x, height, z, "andesite_wall")
    if arm:
        dx, dz = SIDES[arm]
        d.set(x, height + 1, z, slab("smooth_stone"))
        d.set(x + dx, height + 1, z + dz, slab("smooth_stone"))
        d.set(x + dx, height, z + dz, LAMP)
    else:
        d.set(x, height + 1, z, LAMP)
        d.set(x, height + 2, z, slab("smooth_stone"))


def locker(d, x, y, z, facing, colour=BLUE, open=False):
    """A narrow cupboard, two high. The door is a trapdoor, which stands in front of it."""
    dx, dz = SIDES[facing]
    d.box(x, y, z, x, y + 1, z, colour)
    for up in (0, 1):
        d.set(x + dx, y + up, z + dz, trap(facing))


def disc(cx, cz, r):
    """Every column of a round plate."""
    for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
        for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
            if math.hypot(x - cx, z - cz) <= r + .01:
                yield x, z


def tube(d, axis, a1, a2, c, y, block, band=None, every=5, bore=1.6, outer=2.6):
    """A big pipe with a hollow bore, three wide, along x or z. `c` is its middle on the other axis, y its middle layer."""
    for a in range(a1, a2 + 1):
        ring = band and (a - a1) % every == 0
        for i in range(-3, 4):
            for j in range(-3, 4):
                r = math.hypot(i, j)
                at = (a, y + j, c + i) if axis == "x" else (c + i, y + j, a)
                if r <= bore:
                    d.set(*at, "air")
                elif r <= outer:
                    d.set(*at, band if ring else block)
