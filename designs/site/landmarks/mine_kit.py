"""Shared by mine_workshop and mine_office: the colours and the sign of the mine, wheels, small vehicles, furniture."""
from kit import ORDER, SIDES, log, opposite, slab, stairs

ORANGE, BLACK = "orange_concrete", "black_concrete"
PALE, GREY, WHITE = "light_gray_concrete", "gray_concrete", "white_concrete"
STEEL, DARK = "polished_deepslate", "deepslate_tiles"
LAMP = "redstone_lamp"
BARS = "iron_bars"
POST = "iron_bars[east=false,north=false,south=false,west=false]"
CHAIN = "iron_chain[axis=y]"
GLASS = "glass_pane"


def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def hazard(x, y, z):
    """Slanting bands of orange and black."""
    return ORANGE if (x + y + z) // 2 % 2 else BLACK


def face(d, side, plane):
    """A pen for one façade: put(along, layer, out, block); out 0 is the wall itself and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def window(d, side, plane, a1, a2, y1, y2, bars=None, sill=True, frame="trim", glass=GLASS):
    """Glass in the wall, a frame around it and a sill that stands out. `bars` puts a mullion on every so many blocks."""
    put = face(d, side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "accent" if bars and (a - a1 + 1) % bars == 0 else glass)
        put(a, y2 + 1, 0, frame)
        if sill:
            put(a, y1 - 1, 1, slab("trim", top=True))
            put(a, y1 - 1, 0, frame)


def pier(d, side, plane, a, y1, y2, block="accent", cap=True):
    put = face(d, side, plane)
    for y in range(y1, y2 + 1):
        put(a, y, 1, "foundation" if y <= 2 else block)
    if cap:
        put(a, y2 + 1, 1, stairs("trim", opposite(side)))


def diamond(d, side, plane, a, y, r, out=0, thick=1, ground=None):
    """The sign of the mine: a hollow diamond on its tip, its middle at a, y."""
    put = face(d, side, plane)
    for da in range(-r - 1, r + 2):
        for dy in range(-r - 1, r + 2):
            far = abs(da) + abs(dy)
            if r - thick < far <= r:
                put(a + da, y + dy, out, ORANGE)
            elif far == r + 1 or far == r - thick:
                put(a + da, y + dy, out, BLACK)
            elif far < r - thick and ground:
                put(a + da, y + dy, out, ground)


def wheel(d, x, y, z, axis, width=2, hub=ORANGE, out=None, tyre=BLACK, corner="deepslate_tile"):
    """A truck wheel, five across. x, y, z is its lowest corner; `axis` is the way its axle points: x, z, or y for one that lies flat."""
    for w in range(width):
        for a in range(5):
            for b in range(5):
                edge = (a in (0, 4)) and (b in (0, 4))
                inner = 1 <= a <= 3 and 1 <= b <= 3
                block = tyre
                if edge:
                    if axis == "y":
                        block = stairs(corner, "south" if b == 0 else "north")
                    else:
                        low, high = ("south", "north") if axis == "x" else ("east", "west")
                        block = stairs(corner, low if a == 0 else high, top=b == 0)
                elif a == b == 2:
                    block = None if axis == "y" else STEEL
                elif inner:
                    block = hub if (a == 2 or b == 2) else tyre
                at = {"x": (x + w, y + b, z + a), "z": (x + a, y + b, z + w), "y": (x + a, y + w, z + b)}[axis]
                if block:
                    d.set(*at, block)
                else:
                    d.clear(*at, *at)
    if out:
        dx, dz = SIDES[out]
        if axis == "x":
            d.set(x + (width if dx > 0 else -1), y + 2, z + 2, f"polished_blackstone_button[face=wall,facing={out}]")
        else:
            d.set(x + 2, y + 2, z + (width if dz > 0 else -1), f"polished_blackstone_button[face=wall,facing={out}]")


def vehicle(kind, colour=ORANGE):
    """A small vehicle as a part to paste: three wide, its nose to the north (lowest z)."""
    p = {}

    def box(x1, y1, z1, x2, y2, z2, block):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    p[x, y, z] = block

    def axle(z):
        for x in (0, 2):
            p[x, 0, z] = BLACK
    if kind == "pickup":
        box(0, 0, 0, 2, 0, 6, colour)
        box(1, 0, 0, 1, 0, 6, GREY)
        axle(1), axle(5)
        box(0, 1, 0, 2, 1, 1, colour)
        if colour == WHITE:
            box(0, 1, 0, 2, 1, 0, stairs("smooth_quartz", "south"))
        box(0, 1, 2, 2, 1, 3, colour)
        box(0, 2, 2, 2, 2, 3, "black_stained_glass")
        box(0, 3, 2, 2, 3, 3, slab("smooth_stone"))
        p[1, 3, 2] = ORANGE
        box(0, 1, 4, 2, 1, 6, colour)
        p.pop((1, 1, 4)), p.pop((1, 1, 5))
        p[1, 1, 6] = "iron_trapdoor[facing=south,half=bottom,open=true]"
        p[0, 0, 0] = p[2, 0, 0] = LAMP
    elif kind == "van":
        box(0, 0, 0, 2, 0, 6, GREY)
        axle(1), axle(5)
        box(0, 1, 0, 2, 2, 6, colour)
        box(0, 3, 1, 2, 3, 6, slab("smooth_quartz"))
        box(0, 2, 0, 2, 2, 1, "black_stained_glass")
        p[0, 1, 0] = p[2, 1, 0] = LAMP
        for z in range(2, 7):
            p[0, 1, z] = p[2, 1, z] = ORANGE
        p[1, 1, 6] = p[1, 2, 6] = GREY
    elif kind == "tanker":
        box(0, 0, 0, 2, 0, 8, GREY)
        axle(1), axle(5), axle(7)
        box(0, 1, 0, 2, 1, 2, colour)
        box(0, 2, 0, 2, 2, 1, "black_stained_glass")
        box(0, 2, 2, 2, 2, 2, colour)
        box(0, 3, 0, 2, 3, 2, colour)
        for z in range(4, 9):
            for x, a, b in ((0, "east", "east"), (2, "west", "west")):
                p[x, 1, z] = stairs("polished_andesite", a, top=True)
                p[x, 3, z] = stairs("polished_andesite", b)
                p[x, 2, z] = "polished_andesite"
            p[1, 1, z] = p[1, 2, z] = p[1, 3, z] = "polished_andesite" if z % 2 else ORANGE
        p[0, 1, 0] = p[2, 1, 0] = LAMP
    elif kind == "forklift":
        box(0, 0, 2, 2, 0, 5, colour)
        axle(2), axle(5)
        p[1, 1, 5] = p[0, 1, 5] = p[2, 1, 5] = BLACK
        p[1, 1, 4] = stairs("polished_blackstone", "south")
        p[1, 1, 3] = "lever[face=floor,facing=north]"
        for x in (0, 2):
            for y in (1, 2):
                p[x, y, 3] = POST
                p[x, y + (1 if y == 2 else 0), 5] = p.get((x, y + (1 if y == 2 else 0), 5), POST)
            p[x, 2, 5] = POST
            p.pop((x, 3, 5), None)
            for y in range(0, 4):
                p[x, y, 1] = CHAIN if y else STEEL
            p[x, 1, 0] = slab("smooth_stone")
        box(0, 3, 3, 2, 3, 5, slab("polished_blackstone"))
        box(0, 3, 1, 2, 3, 1, STEEL)
        p[1, 0, 1] = p[1, 1, 1] = BARS
        p[1, 1, 0] = slab("smooth_stone")
        for x in range(3):
            p[x, 2, 0] = "barrel[facing=up]" if x != 1 else "spruce_planks"
    return p


def drum(d, x, y, z, colour="orange"):
    d.set(x, y, z, {"orange": "orange_terracotta", "black": BLACK, "blue": "blue_terracotta", "green": "green_terracotta"}[colour])
    d.set(x, y + 1, z, "heavy_weighted_pressure_plate")


def mast(d, x, z, top, sides=("north", "south"), base=1):
    """A light mast with lamps that hang out to some sides."""
    d.set(x, base, z, "foundation")
    for y in range(base + 1, top):
        d.set(x, y, z, "polished_deepslate_wall")
    d.set(x, top, z, STEEL)
    for side in sides:
        dx, dz = SIDES[side]
        d.set(x + dx, top, z + dz, LAMP)
        d.set(x + dx, top + 1, z + dz, slab("polished_blackstone"))
    d.set(x, top + 1, z, slab("polished_blackstone"))


def locker(d, x, y, z, facing, colour=GREY):
    dx, dz = SIDES[facing]
    d.box(x, y, z, x, y + 1, z, colour)
    for up in (0, 1):
        d.set(x + dx, y + up, z + dz, f"iron_trapdoor[facing={facing},half={'top' if up else 'bottom'},open=true]")


def drum_rack(d, x1, x2, z, y=1):
    """Barrels on two shelves."""
    for x in range(x1, x2 + 1):
        d.set(x, y, z, "barrel[facing=south]" if x % 2 else "orange_terracotta")
        d.set(x, y + 1, z, slab("smooth_stone", top=False))
