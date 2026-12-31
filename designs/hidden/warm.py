"""What the gate, the temple and the houses of the wild garden share. Draws nothing by itself."""
import math

from kit import ORDER, SIDES, opposite, slab, stairs

BULB = "waxed_copper_bulb[lit=true]"
FROG = "ochre_froglight"
CANDLES = "candle[candles=3,lit=true]"
HANGING = "lantern[hanging=true]"
RIGHT = {side: ORDER[(i + 1) % 4] for i, side in enumerate(ORDER)}
LEFT = {side: ORDER[(i + 3) % 4] for i, side in enumerate(ORDER)}


def rounded(dx, dz, p=5):
    """Distance from the middle of a square with round corners."""
    return (abs(dx) ** p + abs(dz) ** p) ** (1 / p)


def horseshoe(off, up, half, tall):
    """True inside a horseshoe arch: a circle on two legs that stand a little closer. `up` is 1 on the lowest layer."""
    middle = tall - half
    if up < 1:
        return False
    if up <= middle:
        return abs(off) <= half - (1 if up < middle and half >= 2 and tall >= 5 else 0)
    return math.hypot(off, (up - middle) * half / (half + .35)) <= half + .3


def vines(d, x, top, z, length, berries=.35):
    """Hanging vines with glowing fruit, from layer `top` downwards, for as long as there is nothing in the way."""
    free = []
    for y in range(top, top - length, -1):
        if d.get(x, y, z) is not None:
            break
        free.append(y)
    for i, y in enumerate(free):
        part = "cave_vines" if i == len(free) - 1 else "cave_vines_plant"
        d.set(x, y, z, f"{part}[berries={str(d.random.random() < berries).lower()}]")


def free(d, x, y, z, block):
    """Only where nothing is."""
    if d.get(x, y, z) is None:
        d.set(x, y, z, block)
        return True
    return False


def capital(d, x, y, z, material="trim", tips=None):
    """Fronds that spread from the top of a column: upside-down stairs on four sides, and something in the corners."""
    for side, (dx, dz) in SIDES.items():
        free(d, x + dx, y, z + dz, stairs(material, opposite(side), top=True))
    if tips:
        for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            free(d, x + dx, y, z + dz, tips)


def seat(d, x, y, z, back, material="wood"):
    """A chair whose back is on that side."""
    d.set(x, y, z, stairs(material, back))


def leaf(name="azalea"):
    return name + "_leaves[persistent=true]"


def settle(d):
    """Last of all: whatever hangs needs something firm above it. Leaves do not hold vines, moss among them does."""
    for (x, y, z), block in sorted(d.blocks.items(), key=lambda item: -item[0][1]):
        if block and block.startswith(("cave_vines", "hanging_roots")) and (x, y, z) in d.blocks:
            above = d.get(x, y + 1, z)
            if above is None:
                d.clear(x, y, z, x, y, z)
            elif "_leaves" in above:
                d.set(x, y + 1, z, "moss_block")
