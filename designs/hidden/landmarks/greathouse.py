"""What the great houses on the highest terrace share: ways to cut rooms out of a mass, fern columns, lamps, seats and plants. Draws nothing itself."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../.."), os.path.join(HERE, "../../monuments")]
from kit import Design, stairs, slab, log, opposite, SIDES, ORDER, join

BULB = "waxed_copper_bulb[lit=true]"
STEP = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}
RIGHT = {side: ORDER[(i + 1) % 4] for i, side in enumerate(ORDER)}
ROCK = {"wall", "cobbles", "foundation", "accent", "trim", "roof"}


def area(d, test):
    return {(x, z) for x in range(d.size) for z in range(d.size) if test(x, z)}


def rect(x1, z1, x2, z2):
    return {(x, z) for x in range(min(x1, x2), max(x1, x2) + 1) for z in range(min(z1, z2), max(z1, z2) + 1)}


def oval(cx, cz, rx, rz=None):
    rz = rz or rx
    return {(x, z) for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1) for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1)
            if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1.0}


def rounded(x1, z1, x2, z2, cut=1):
    """A rectangle without its corners."""
    return {(x, z) for x, z in rect(x1, z1, x2, z2) if min(x - x1, x2 - x) + min(z - z1, z2 - z) >= cut}


def around(cells):
    return {(x + a, z + b) for x, z in cells for a in (-1, 0, 1) for b in (-1, 0, 1)} - set(cells)


def room(d, cells, y, tall, floor="floor", lining=None, ceiling=None, only=None):
    """Hollows out these cells above floor layer y, `tall` layers high (a number, or a function of x and z for vaults). The walls around it
    get a `lining` where there is something solid, and below the ground everywhere."""
    high = tall if callable(tall) else lambda x, z: tall
    for x, z in cells:
        top = y + int(high(x, z))
        d.box(x, y + 1, z, x, top, z, "air")
        d.set(x, y, z, floor)
        if ceiling:
            d.set(x, top + 1, z, ceiling)
    if lining:
        for x, z in around(cells):
            if not (0 <= x < d.size and 0 <= z < d.size):
                continue
            near = [high(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (x + a, z + b) in cells]
            for up in range(1, int(max(near)) + 1):
                here = d.get(x, y + up, z)
                if y + up > 0 and (x in (0, d.size - 1) and z > d.size * 0.4 or z == d.size - 1):
                    continue            # the outer skin stays what it is
                if y + up > 0 and any(d.get(x + a, y + up, z + b) is None for a, b in STEP.values()):
                    continue            # nor does it show through where the wall is thin
                if here in ROCK or here is None and y + up <= 0:
                    d.set(x, y + up, z, lining)


def vault(cx, cz, rx, rz, low, high):
    """Heights for a room with a shallow dome: `low` at the edge and `high` in the middle."""
    return lambda x, z: low + (high - low) * math.sqrt(max(0.0, 1 - ((x - cx) / (rx + 0.5)) ** 2 - ((z - cz) / (rz + 0.5)) ** 2))


def open_(d, x1, y1, z1, x2, y2, z2):
    d.box(x1, y1, z1, x2, y2, z2, "air")


def fern_column(d, x, z, y1, y2, shaft="trim", foot="trim", leaves=False, wide=True):
    """A column with a broad foot and a capital that opens like a fern, between two floors: it fills layers y1 to y2."""
    d.box(x, y1, z, x, y2, z, shaft)
    for side, (dx, dz) in SIDES.items():
        if d.get(x + dx, y1, z + dz) in (None, "air"):
            d.set(x + dx, y1, z + dz, stairs(foot, opposite(side)))
        if d.get(x + dx, y2, z + dz) in (None, "air"):
            d.set(x + dx, y2, z + dz, stairs(foot, opposite(side), top=True))
    if wide:
        for a in (-1, 1):
            for b in (-1, 1):
                if d.get(x + a, y2, z + b) in (None, "air"):
                    d.set(x + a, y2, z + b, "azalea_leaves[persistent=true]" if leaves else slab(foot, top=True))


def seat(d, x, y, z, looks, material="wood"):
    """A chair for somebody who looks this way."""
    d.set(x, y, z, stairs(material, opposite(looks)))


def table(d, x1, z1, x2, z2, y, top="wood"):
    d.box(x1, y, z1, x2, y, z2, slab(top, top=True))


def vines(d, x, y, z, long, berries=True):
    """Hangs from the block above layer y."""
    for i in range(long):
        if d.get(x, y - i, z) not in (None, "air"):
            return
    for i in range(long):
        last = i == long - 1
        d.set(x, y - i, z, "cave_vines[berries=true]" if last and berries else "cave_vines[berries=false]" if last else "cave_vines_plant[berries=%s]" % ("true" if berries and i % 2 else "false"))


def lamp(d, x, y, z, chain=1, kind="lantern"):
    """Hangs from the ceiling: the lantern on layer y and `chain` links above it."""
    d.set(x, y, z, kind + "[hanging=true]")
    for i in range(chain):
        d.set(x, y + 1 + i, z, "waxed_copper_chain[axis=y]")


def rolling_stone(d, x, y, z, across="x", radius=2, stone="foundation", heart="waxed_chiseled_copper"):
    """A disc of stone that rolls sideways in front of a door, one block thick; x, y, z is its middle."""
    for a in range(-radius, radius + 1):
        for b in range(-radius, radius + 1):
            if math.hypot(a, b) <= radius + 0.35:
                d.set(x + (a if across == "x" else 0), y + b, z + (a if across == "z" else 0), heart if a == b == 0 else stone)


def noise(x, y, z, salt=0):
    """Between 0 and 1, the same every time."""
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + salt * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535


def plants(x, y, z, salt=0):
    n = noise(x, y, z, salt)
    return ("short_grass" if n < 0.24 else "fern" if n < 0.42 else "azalea" if n < 0.5 else "flowering_azalea" if n < 0.58 else "torchflower" if n < 0.65
            else "moss_carpet" if n < 0.82 else None)


def garden(d, cells, y, salt=0, floor=True):
    """Moss with things growing on it, on floor layer y."""
    for x, z in cells:
        if floor:
            d.set(x, y, z, "grass")
        if d.get(x, y + 1, z) is None:
            d.set(x, y + 1, z, plants(x, y, z, salt))


def show(*shots):
    pass


def overgrow(d, y1, y2, z2, salt=0, rock="cobbles"):
    """Moss, ferns and hanging plants on the living rock at the back of the plot, down to z2."""
    for x in range(d.size):
        for z in range(z2 + 1):
            for y in range(y1, y2 + 1):
                if d.get(x, y, z) != rock:
                    continue
                n = noise(x, y, z, salt)
                patch = noise(x // 4, y // 4, z // 4, salt + 1)
                if d.get(x, y + 1, z) in (None, "air") and patch > 0.25:
                    d.set(x, y, z, "moss_block")
                    if n < 0.45:
                        d.set(x, y + 1, z, "fern" if n < 0.15 else "azalea" if n < 0.22 else "moss_carpet")
                elif z < d.size - 1 and d.get(x, y, z + 1) is None and n < 0.05 and y > y1 + 4:
                    d.set(x, y, z + 1, "azalea_leaves[persistent=true]")
                    vines(d, x, y - 1, z + 1, 1 + int(n * 100))


def spiral(d, cx, cz, r1, r2, floor, halves, start, turn, block="trim", rail="wood_fence", head=4):
    """Curved stairs between two radii that climb from this floor by so many half blocks. They begin at angle `start` (0 east, 90 south, 180 west,
    270 north) and go on for `turn` degrees. Opens the floor above and gives the opening a rail on its inner side. Returns the cells."""
    cells = {}
    for x in range(d.size):
        for z in range(d.size):
            if r1 < math.hypot(x - cx, z - cz) <= r2:
                at = (math.degrees(math.atan2(z - cz, x - cx)) - start) * (1 if turn > 0 else -1) % 360
                if at < abs(turn):
                    cells[x, z] = int(at / abs(turn) * halves) + 1
    top = floor + halves // 2
    for (x, z), step in cells.items():
        y = floor + (step + 1) // 2
        d.box(x, y + 1, z, x, max(y + 3, min(top + head, y + 4)), z, "air")
        d.box(x, floor + 1, z, x, y, z, block)
        d.set(x, y, z, slab(block) if step % 2 else block)
    for x in range(d.size):
        for z in range(d.size):
            if (x, z) not in cells and d.get(x, top, z) not in (None, "air") and d.get(x, top + 1, z) == "air":
                low = [cells[x + a, z + b] for a, b in STEP.values() if (x + a, z + b) in cells]
                if low and max(low) < halves - 2:
                    d.set(x, top + 1, z, rail)
    return set(cells)
