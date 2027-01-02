"""The masts of the ropeway. Saves nothing."""
from cable_kit import *

C = 7
LATTICE = "sandstone_wall"


def mast(d, rope, decks, knots):
    """`rope` is the layer where the ropes lie. Below it the mast is only one block wide for as far down as a cabin reaches, so that two can pass.
    `decks` = the lower platform and the one where the neck begins; `knots` = the layers with horizontal struts."""
    low, neck = decks

    def half(y):
        return round(6 - 4.4 * (y / neck) ** 0.9)

    for sx in (-1, 1):                                              # Four feet, each on its own
        for sz in (-1, 1):
            x1, x2 = sorted((C + 4 * sx, C + 7 * sx))
            z1, z2 = sorted((C + 4 * sz, C + 7 * sz))
            d.box(x1, 0, z1, x2, 1, z2, "stone_bricks")
            d.box(x1, 2, z1, x2, 2, z2, lambda x, y, z: slab("stone_brick"))
            d.set(C + 6 * sx, 2, C + 6 * sz, STEEL)
            for y in range(2, neck + 1):
                h = half(y)
                band = CREAM if (y // 5) % 3 == 2 else RED
                d.set(C + h * sx, y, C + h * sz, band)
                if y < neck * 0.55:                                 # Angle irons: the lower half is stouter
                    d.set(C + (h - 1) * sx, y, C + h * sz, band)
                    d.set(C + h * sx, y, C + (h - 1) * sz, band)
                if half(y + 1) != h and y < neck:
                    d.set(C + h * sx, y + 1, C + h * sz, band)

    def sides(a, y, h, block):
        for x, z in ((C + a, C - h), (C + a, C + h), (C - h, C + a), (C + h, C + a)):
            if d.get(x, y, z) is None:
                d.set(x, y, z, block)

    for y in knots:
        h = half(y)
        for a in range(-h, h + 1):
            sides(a, y, h, LATTICE if y not in (low, neck) else RED)
    for y1, y2 in zip([2] + knots, knots):                          # Crossed braces in every panel
        h1, h2 = half(y1), half(y2)
        steps = max((y2 - y1), h1 + h2)
        last = None
        for i in range(steps + 1):
            t = i / steps
            y = round(y1 + (y2 - y1) * t)
            h = half(y)
            a = round(-h1 + (h1 + h2) * t)
            for at in {(a, y), (last, y) if last is not None else (a, y)}:   # No gaps at the corners
                for each in (at[0], -at[0]):
                    if abs(each) < h:
                        sides(each, y, h, LATTICE)
            last = a

    # Up to the lower deck beside one foot, then up the middle
    d.box(10, 0, 10, 11, 1, 11, "stone_bricks")
    d.box(10, 2, 10, 10, low, 10, STEEL)
    for y in range(1, low + 1):
        d.set(9, y, 10, ladder("west"))
    h = half(low)
    for x in range(C - h + 1, C + h):
        for z in range(C - h + 1, C + h):
            if (abs(x - C) >= h - 2 or abs(z - C) >= h - 2 or x == C and z > C) and (x, z) != (9, 10):
                d.set(x, low, z, GRATING)
    d.box(C - 1, low, C - 1, C + 1, low, C + 1, GRATING)
    for a in range(-h, h + 1):
        sides(a, low + 1, h, BARS)
    for at in [(x, y, z) for x in (8, 9) for y in (low + 1, low + 2, low + 3) for z in (9, 10)]:   # Headroom over the first ladder
        if d.get(*at) == LATTICE:
            d.clear(*at, *at)
    d.box(C, low, C, C, neck, C, STEEL)
    for y in range(low + 1, neck + 1):
        d.set(C, y, C + 1, ladder("south"))
    for x in range(C - 3, C + 4):
        for z in range(C - 4, C + 5):
            if (x, z) != (C, C + 1) and d.get(x, neck, z) is None and abs(x - C) + abs(z - C) < 7:
                d.set(x, neck, z, GRATING)
            rim = abs(x - C) == 3 or abs(z - C) == 4
            if rim and abs(x - C) + abs(z - C) < 7:
                d.set(x, neck, z, STEEL)
                d.set(x, neck + 1, z, BARS)

    # The neck
    top = rope + 4
    for z in (5, 9):
        for y in range(neck + 1, top):
            d.set(C, y, z, CREAM if (y // 5) % 3 == 2 else RED)
    for y in range(neck + 1, top):
        d.set(C, y, 6, ladder("south"))
    for i, y in enumerate(range(neck + 4, rope - 2)):
        d.set(C, y, 8, [STEEL, BARS, BARS][i % 3])
    for z, way in ((4, "south"), (10, "north")):                    # Gussets where it stands on the deck
        d.set(C, neck + 1, z, stairs("polished_deepslate", way))

    # The head: two arms with a walkway between them, saddles, and a gantry to lift the ropes with
    arm = rope - 2
    for z in (5, 9):
        d.box(4, arm, z, 10, arm, z, RED)
        for s in (-1, 1):
            d.set(C + s, arm - 1, z, RED)
            d.set(C + 2 * s, arm - 1, z, stairs("mangrove", "east" if s < 0 else "west", top=True))
            d.set(C + s, arm - 2, z, stairs("mangrove", "east" if s < 0 else "west", top=True))
    for x in range(5, 10):
        for z in (6, 7, 8):
            if (x, z) != (C, 6):
                d.set(x, arm, z, GRATING)
    for x in (5, 6, 8, 9):
        for z in (5, 9):
            d.set(x, rope - 1, z, BARS)
    for n, x in enumerate((4, 10)):
        d.box(x, arm, 5, x, arm, 9, RED)
        d.box(x, rope - 1, 5, x, rope - 1, 9, STEEL)
        for z, way in ((4, "south"), (10, "north")):
            d.set(x, rope - 1, z, stairs("polished_deepslate", way, top=True))
        d.box(x, rope, 6, x, rope, 8, chain("z"))
        out = x - 1 if n == 0 else x + 1
        for z in (5, 7, 9):                                         # Rollers along the saddle
            d.set(out, rope - 1, z, f"grindstone[face=wall,facing={'west' if n == 0 else 'east'}]")
        d.mark(x, rope, C, "cable", None, n)
        d.box(x, rope + 2, C, x, rope + 2, C, chain())
        d.set(x, rope + 1, C, "grindstone[face=ceiling,facing=east]")
        d.set(x, rope + 3, C, STEEL)
    for z in (5, 9):
        d.box(3, rope + 3, z, 11, rope + 3, z, RED)
        for s, way in ((-1, "east"), (1, "west")):
            d.set(C + 2 * s, rope + 2, z, stairs("mangrove", way, top=True))
            d.set(C + s, rope + 2, z, RED)
            d.set(C + s, rope + 1, z, stairs("mangrove", way, top=True))
            d.set(C + 5 * s, rope + 3, z, stairs("mangrove", way, top=True))
    for z in (6, 7, 8):
        for x in (3, 4, 5, 9, 10, 11):
            d.set(x, rope + 3, z, d.get(x, rope + 3, z) or GRATING)
        for x in (6, 8):
            d.set(x, rope + 3, z, GRATING)
    d.set(C, rope + 3, 7, GRATING)
    d.set(C, rope + 3, 8, GRATING)
    for z in (5, 9):
        d.set(C, top, z, LAMP)
    for x in (4, 10):                                               # Lamps under the arms and on the decks
        d.set(x, arm - 1, 7, LAMP)
    for s in (-1, 1):
        d.set(C + 3 * s, neck + 1, C, LAMP)
        d.set(C + h * s, low + 1, C, LAMP)
