"""What the sheds, the hall and the campus of the ring under the fields share: colours, stairs that dig their own way, round things, furniture, the sign,
and the shed itself, which looks the same wherever it stands."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, log, opposite, slab, stairs

CYAN, PALE, GREY, DARK, WHITE = "cyan_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate", "white_concrete"
STEEL, SMOOTH = "polished_andesite", "smooth_stone"
COPPER, CUT = "waxed_copper_block", "waxed_cut_copper"
LAMP, BARS, GRATE = "redstone_lamp", "iron_bars", "waxed_copper_grate"
MESH = "iron_trapdoor[facing=north,half=top,open=false]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def lever(face="floor", facing="north"):
    return f"lever[face={face},facing={facing}]"


def button(face="floor", facing="north", kind="stone"):
    return f"{kind}_button[face={face},facing={facing}]"


def flap(facing, kind="iron"):
    """A trapdoor standing upright. It hangs on the block behind it and looks towards `facing`."""
    return f"{kind}_trapdoor[facing={facing},half=bottom,open=true]"


def right(side, turns=1):
    return ORDER[(ORDER.index(side) + turns) % 4]


def flight(d, x, y, z, facing, rise, width=1, material="polished_andesite", under="polished_andesite", room=4):
    """Like Design.flight, but what lies above the steps is dug out below ground, where whatever is not drawn is earth."""
    dx, dz = SIDES[facing]
    wx, wz = SIDES[right(facing)]
    for w in range(width):
        for i in range(rise):
            px, pz = x + dx * i + wx * w, z + dz * i + wz * w
            for up in range(1, room + 1):
                d.set(px, y + i + up, pz, "air")
            d.set(px, y + i, pz, stairs(material, facing))
            if under and i:
                d.set(px, y + i - 1, pz, under if i == 1 or under != material else stairs(material, opposite(facing), top=True))


def drum(d, x1, x2, cy, cz, inner, outer, block):
    """A ring or disc lying along x, everything further out than `inner` and up to `outer`."""
    for y in range(math.floor(cy - outer), math.ceil(cy + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(y - cy, z - cz) <= outer:
                d.box(x1, y, z, x2, y, z, block)


def hoop(d, cx, cy, z1, z2, inner, outer, block):
    """The same, seen from the south."""
    for y in range(math.floor(cy - outer), math.ceil(cy + outer) + 1):
        for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
            if inner < math.hypot(y - cy, x - cx) <= outer:
                d.box(x, y, z1, x, y, z2, block)


def sign(put, a, y, r=2, gap=None):
    """Two rings that overlap, cyan and light grey. a, y is the middle of the left one; they are linked like a chain."""
    gap = gap or r + 1
    cells = {}
    for n, colour in ((1, PALE), (0, CYAN)):
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                if r - 0.6 < math.hypot(i, j) <= r + 0.45:
                    at = (a + n * gap + i, y + j)
                    if n == 0 and at in cells and j > 0:
                        continue
                    cells[at] = colour
    for (i, j), colour in cells.items():
        put(i, j, colour)


def locker(d, x, y, z, facing, n=0):
    dx, dz = SIDES[facing]
    d.box(x, y, z, x, y + 1, z, [PALE, CYAN, PALE, GREY][n % 4])
    d.set(x + dx, y + 1, z + dz, button("wall", facing))


def phone(d, x, y, z, facing):
    """On the wall behind this place."""
    dx, dz = SIDES[facing]
    d.set(x - dx, y, z - dz, CYAN)
    d.set(x, y, z, f"tripwire_hook[facing={facing}]")


def seat(d, x, y, z, back, kind="wood"):
    """A chair whose back is towards `back`."""
    d.set(x, y, z, stairs(kind, back))


def desk(d, x, y, z, top="smooth_quartz_slab[type=top]"):
    d.set(x, y, z, top)


def bike(d, x, y, z, along="z", colour="red"):
    """Three blocks long, from x, z on. Two wheels, a frame, a saddle."""
    dx, dz = (0, 1) if along == "z" else (1, 0)
    wheel = f"grindstone[face=floor,facing={'east' if along == 'z' else 'north'}]"
    d.set(x, y, z, wheel)
    d.set(x + dx, y, z + dz, chain(along))
    d.set(x + 2 * dx, y, z + 2 * dz, wheel)
    d.set(x, y + 1, z, lever("floor", "north" if along == "x" else "east"))
    d.set(x + 2 * dx, y + 1, z + 2 * dz, colour + "_carpet")


def track(d, points, y, every=6, bed="gravel", start=0):
    """Rails through these corners. Where a cart gets its push, a block of redstone lies under it."""
    path = []
    for (x1, z1), (x2, z2) in zip(points, points[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1))
        path += [(x1 + (x2 - x1) * i // n, z1 + (z2 - z1) * i // n) for i in range(n)]
    path.append(points[-1])
    name = lambda a, b: next(side for side, step in SIDES.items() if step == (b[0] - a[0], b[1] - a[1]))
    since = start
    for i, at in enumerate(path):
        sides = [name(at, path[j]) for j in (i - 1, i + 1) if 0 <= j < len(path)]
        if len(sides) == 1:
            sides.append(opposite(sides[0]))
        straight = sides[0] == opposite(sides[1])
        shape = ("north_south" if sides[0] in ("north", "south") else "east_west") if straight else "_".join(sorted(sides, key=lambda s: s in ("east", "west")))
        since += 1
        push = straight and since >= every
        if push:
            since = 0
        d.set(at[0], y - 1, at[1], "redstone_block" if push else bed)
        d.set(at[0], y, at[1], f"{'powered_rail[powered=true,' if push else 'rail['}shape={shape}]")


# ------------------------------------------------------------------------------------------------ The shed in the fields

def shed(d):
    """Everything that can be seen from the fields. Eleven by nine, a door to the south, no window. Nothing in here may depend on chance."""
    d.box(0, 0, 0, 14, 0, 14, "grass")
    d.box(1, 0, 2, 13, 0, 12, "gravel")
    d.box(1, -1, 2, 13, -1, 12, PALE)                             # something for it to lie on, and the lid of the shaft
    d.box(6, 0, 12, 8, 0, 14, "paving")
    for x in range(0, 15):                                        # the fence
        for z in (1, 13):
            d.set(x, 1, z, "iron_bars" if x % 4 and not (z == 13 and 6 <= x <= 8) else None)
            d.set(x, 2, z, "iron_bars" if x % 4 and not (z == 13 and 6 <= x <= 8) else None)
    for z in range(1, 14):
        for x in (0, 14):
            d.box(x, 1, z, x, 2, z, "iron_bars")
    for x, z in [(x, z) for x in (0, 14) for z in (1, 5, 9, 13)] + [(x, 1) for x in (4, 8, 12)] + [(x, 13) for x in (4, 5, 9, 12)]:
        d.box(x, 1, z, x, 2, z, "trim_wall")
    for x in (5, 9):                                              # its gate, pushed back
        d.set(x, 1, 13, "trim"), d.set(x, 2, 13, "trim"), d.set(x, 3, 13, LAMP)
    for y in (1, 2):
        d.set(10, y, 14, None)

    d.box(2, 0, 3, 12, 0, 11, "foundation")                       # the walls: panels set back between piers
    d.walls(2, 1, 3, 12, 5, 11, "wall")
    d.walls(2, 1, 3, 12, 1, 11, "foundation")
    for x in (2, 3, 11, 12):
        for z in (3, 11):
            d.box(x, 1, z, x, 5, z, "accent")
    for x in (2, 12):
        for z in (4, 7, 10):
            d.box(x, 1, z, x, 5, z, "accent")
    for x in (1, 13):                                             # plinth and eaves stand forward
        for z in range(3, 12):
            d.set(x, 5, z, stairs("trim", "east" if x == 1 else "west", top=True))
            if z in (3, 11):
                d.box(x, 1, z, x, 4, z, "accent")
    for z in (2, 12):
        for x in range(1, 14):
            d.set(x, 5, z, stairs("trim", "south" if z == 2 else "north", top=True))
            if x in (2, 12):
                d.box(x, 1, z, x, 4, z, "accent")
    d.box(1, 6, 2, 13, 6, 12, slab("trim"))
    d.box(2, 6, 3, 12, 6, 11, "flat_roof")
    d.box(3, 5, 4, 11, 5, 10, "accent")                           # under the gravel

    for x, z, side in ((2, 5, "west"), (2, 6, "west"), (2, 8, "west"), (2, 9, "west"), (12, 5, "east"), (12, 6, "east"), (12, 8, "east"), (12, 9, "east")):
        dx = SIDES[side][0]                                       # louvres
        for y in (3, 4):
            d.set(x, y, z, DARK)
            d.set(x + dx, y, z, flap(side))
    for x in (6, 7, 8):
        for y in (2, 3, 4):
            d.set(x, y, 3, DARK)
            d.set(x, y, 2, flap("north"))

    d.box(4, 7, 5, 5, 7, 6, PALE)                                 # on the roof: a fan, and two pipes with caps
    d.box(4, 8, 5, 5, 8, 6, "iron_trapdoor[facing=north,half=bottom,open=false]")
    for x, z in ((9, 8), (10, 5)):
        d.set(x, 7, z, "trim_wall"), d.set(x, 8, z, slab("trim"))

    d.box(3, 1, 12, 4, 2, 12, PALE)                               # the humming box
    d.set(3, 3, 12, slab("polished_deepslate")), d.set(4, 3, 12, slab("polished_deepslate"))
    d.set(3, 2, 13, None)
    d.set(4, 4, 12, chain())
    d.set(10, 1, 12, PALE), d.set(11, 1, 12, PALE), d.set(11, 2, 12, "lightning_rod[facing=up]"), d.set(10, 2, 12, flap("south"))

    d.box(6, 1, 11, 8, 4, 11, "accent")                           # the door, wedged open
    d.set(7, 1, 11, "iron_door[facing=north,half=lower,hinge=left,open=true]")
    d.set(7, 2, 11, "iron_door[facing=north,half=upper,hinge=left,open=true]")
    d.set(7, 3, 11, LAMP)
    d.set(6, 1, 12, button("floor", "north", "polished_blackstone"))
    d.set(6, 3, 12, CYAN), d.set(7, 3, 12, slab("trim", top=True)), d.set(8, 3, 12, PALE)


#            corner  floor  the niche in the wall
LANDINGS = [("nw", -5), ("ne", -10), ("se", -15), ("sw", -20), ("nw", -25), ("ne", -30)]


def niche(corner, floor):
    """The space beside a landing, as a box of air: x1, y1, z1, x2, y2, z2. Those to the south are little rooms."""
    return {"nw": (1, floor + 1, 2, 2, floor + 3, 4), "ne": (12, floor + 1, 2, 13, floor + 3, 4),
            "se": (8, floor + 1, 11, 13, floor + 3, 13), "sw": (1, floor + 1, 11, 6, floor + 3, 13)}[corner]


def shaft(d, tread="polished_andesite", lining=WHITE, band=CYAN, cage=True):
    """Under the shed: 32 layers of stairs around a lift, and the lobby at the bottom. Steps are two wide, five to a side."""
    d.box(1, -33, 1, 13, -1, 12, lambda x, y, z: lining if x in (1, 2, 12, 13) or z in (1, 11, 12) or y < -31 else None)
    d.box(0, -33, 1, 0, -2, 14, lining), d.box(14, -33, 1, 14, -2, 14, lining)
    d.box(0, -33, 0, 14, -2, 0, None)
    d.box(0, -33, 11, 14, -2, 14, lining)
    d.dig(3, -31, 2, 11, -2, 10)
    d.box(3, -1, 2, 11, -1, 3, lining)
    d.box(2, -33, 1, 12, -32, 11, SMOOTH)
    for y in range(-31, -1):                                      # ribs
        for a in (3, 7, 11):
            d.set(a, y, 1, PALE), d.set(a, y, 11, PALE)
        for a in (2, 6, 10):
            d.set(2, y, a, PALE), d.set(12, y, a, PALE)
    for y in (-28, -23, -18, -13, -8, -3):                        # rings that tell how deep one is
        for x in range(3, 12):
            d.set(x, y, 1, band), d.set(x, y, 11, band)
        for z in range(2, 11):
            d.set(2, y, z, band), d.set(12, y, z, band)
    # The room in the shed
    d.dig(3, -1, 4, 4, 0, 8)
    d.clear(3, 1, 4, 11, 4, 10)
    d.box(3, 0, 9, 11, 0, 10, SMOOTH)
    d.box(3, -1, 9, 11, -1, 10, lining)
    d.box(10, 0, 4, 11, 0, 8, SMOOTH)
    d.box(10, -1, 4, 11, -1, 8, lining)
    under = "polished_andesite"
    runs = [("w", 0), ("n", -5), ("e", -10), ("s", -15), ("w", -20), ("n", -25)]
    for side, top in runs:
        for i in range(5):
            y = top - i
            for w in (0, 1):
                x, z, up = {"w": (3 + w, 8 - i, "south"), "n": (5 + i, 2 + w, "west"), "e": (10 + w, 4 + i, "north"), "s": (9 - i, 9 + w, "east")}[side]
                d.set(x, y, z, stairs(tread, up))
                d.set(x, y - 1, z, stairs(under, opposite(up), top=True) if i < 4 else under)
    for corner, floor in LANDINGS:
        x, z = (3 if "w" in corner else 10), (2 if "n" in corner else 9)
        d.box(x, floor, z, x + 1, floor, z + 1, SMOOTH)
        x1, y1, z1, x2, y2, z2 = niche(corner, floor)
        d.dig(x1, y1, z1, x2, y2, z2)
        d.box(x1, floor, z1, x2, floor, z2, STEEL)
        d.set(x + (corner[1] == "e"), floor + 4, 1 if "n" in corner else 11, LAMP)
    for i in range(2):                                            # the last two steps
        d.box(10, -30 - i, 4 + i, 11, -30 - i, 4 + i, stairs(tread, "north"))
    d.box(10, -31, 4, 11, -31, 4, under)
    # The lift in the middle
    d.box(5, -31, 4, 9, 2, 8, lambda x, y, z: (STEEL if x in (5, 9) and z in (4, 8) else BARS) if x in (5, 9) or z in (4, 8) else "air")
    for y in range(-28, 0, 5):
        d.walls(5, y, 4, 9, y, 8, STEEL)
    d.box(5, 3, 4, 9, 3, 8, lambda x, y, z: STEEL if x in (5, 9) or z in (4, 8) else None)
    d.box(6, 3, 6, 8, 3, 6, DARK), d.set(7, 4, 6, DARK), d.set(6, 4, 6, "grindstone[face=floor,facing=north]"), d.set(8, 4, 6, GREY)
    d.dig(6, -31, 8, 8, -29, 8)                                   # its doors below and above
    for x in (6, 8):
        d.box(x, -31, 8, x, -30, 8, flap("south"))
    d.box(6, 1, 8, 8, 2, 8, flap("south"))
    if cage:
        d.box(6, -17, 5, 8, -17, 7, CYAN)
        d.box(6, -13, 5, 8, -13, 7, CYAN), d.set(7, -13, 6, LAMP)
        for x in (6, 8):
            d.box(x, -16, 5, x, -14, 5, STEEL)
        d.box(7, -12, 6, 7, 2, 6, chain())
        d.dig(7, -16, 8, 8, -14, 8)                               # somebody forced the gate to get out
        d.set(6, -16, 8, flap("south")), d.set(6, -15, 8, flap("south"))
    # The lobby
    d.dig(3, -31, 11, 11, -28, 13)
    d.box(2, -32, 11, 12, -32, 14, SMOOTH), d.box(5, -32, 9, 9, -32, 14, CYAN), d.box(6, -32, 9, 8, -32, 14, SMOOTH)
    d.dig(5, -31, 14, 9, -28, 14)
    for x in (4, 10):
        d.box(x, -31, 14, x, -27, 14, STEEL)
    d.box(4, -27, 14, 10, -27, 14, STEEL)
    for x in (4, 10):
        d.set(x, -27, 12, LAMP)
    d.box(3, -32, 2, 11, -32, 10, lambda x, y, z: SMOOTH if (x + z) % 2 else STEEL)
    d.mark(7, -31, 14, "tunnel", "south")
