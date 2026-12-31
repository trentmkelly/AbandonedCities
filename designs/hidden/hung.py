"""What the towers that hang from the roof of the cavern have in common. Draws nothing by itself.

The mast runs down the middle of the plot, through block 7, 7. Angles are in turns: 0 is south, where the footbridge arrives, a quarter is east."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../monuments"))
from kit import Design, ORDER, SIDES, family, opposite, split, stairs
from sculpt import both, carve, minus, np, turned_on_lathe

S, C, M = 15, 7, 7.5
LOW, HIGH = -14, 22
LAMP = "waxed_copper_bulb[lit=true]"
CHAIN = "iron_chain[axis=y]"


def tower(id, name):
    d = Design(id, name, type="hanging", size=S, world="hidden")
    d.entrance = C
    return d


def void(d, x, y, z):
    """Empty space. Nothing drawn would count as earth from layer 0 downwards."""
    if y <= 0:
        d.set(x, y, z, "air")
    else:
        d.blocks.pop((x, y, z), None)


def empty(d, x, y, z):
    return d.get(x, y, z) in (None, "air")


def cells(r, inner=-1, cx=C, cz=C):
    return [(x, z) for z in range(S) for x in range(S) if inner < math.hypot(x - cx, z - cz) <= r]


def eight(r, inner=-1):
    """The same, but an octagon. r is half its width."""
    def far(x, z):
        a, b = abs(x - C), abs(z - C)
        return max(a, b, (a + b) / 1.42)
    return [(x, z) for z in range(S) for x in range(S) if inner < far(x, z) <= r]


def disc(d, y, r, block, inner=-1, y2=None):
    for level in range(y, (y if y2 is None else y2) + 1):
        for x, z in cells(r, inner):
            d.set(x, level, z, block)


def rim(where):
    """The outermost blocks of a set of columns."""
    where = set(where)
    return [(x, z) for x, z in where if any((x + a, z + b) not in where for a, b in SIDES.values())]


def spot(r, turn):
    return int(math.floor(M + r * math.sin(turn * 2 * math.pi))), int(math.floor(M + r * math.cos(turn * 2 * math.pi)))


def lathe(profile):
    return turned_on_lathe((M, 0, M), sorted(profile))


def octagon(profile):
    """Like lathe, but with eight flat sides."""
    heights, radii = [h for h, _ in sorted(profile)], [r for _, r in sorted(profile)]

    def field(x, y, z):
        a, b = np.abs(x - M), np.abs(z - M)
        return np.maximum.reduce([np.maximum(np.maximum(a, b), (a + b) / 1.4142) - np.interp(y, heights, radii), heights[0] - y, y - heights[-1]])
    return field


def outward(x, z):
    """The side that leads away from the middle."""
    dx, dz = x - C, z - C
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")


def square_ring(k):
    """The blocks around a square, clockwise seen from above, from the middle of the south side."""
    path = [(C - i, C + k) for i in range(k + 1)] + [(C - k, C + k - i) for i in range(1, 2 * k + 1)] + [(C - k + i, C - k) for i in range(1, 2 * k + 1)]
    path += [(C + k, C - k + i) for i in range(1, 2 * k + 1)] + [(C + k - i, C + k) for i in range(1, k)]
    return path


def round_path(r, start, end, steps=400):
    """Blocks along part of a circle, each beside the one before."""
    path = []
    for i in range(steps + 1):
        at = spot(r, start + (end - start) * i / steps)
        if not path or at != path[-1]:
            if path and at[0] != path[-1][0] and at[1] != path[-1][1]:
                a, b = (path[-1][0], at[1]), (at[0], path[-1][1])
                path.append(max(a, b, key=lambda p: math.hypot(p[0] - C, p[1] - C)))
            path.append(at)
    return path


def climb(d, path, y, material="wood", under=True, room=3):
    """Stairs along these blocks, the first on layer y, one layer up each. Opens the floors above them."""
    done = {}
    for i, (x, z) in enumerate(path):
        (ax, az), (bx, bz) = (path[i - 1], (x, z)) if i else ((x, z), path[1])
        side = next(s for s, v in SIDES.items() if v == (bx - ax, bz - az))
        done[x, y + i, z] = side
    for (x, h, z), side in done.items():
        for up in range(1, room + 1):
            if (x, h + up, z) not in done:
                void(d, x, h + up, z)
    for (x, h, z), side in done.items():
        d.set(x, h, z, stairs(material, side))
        if under and h > y and (x, h - 1, z) not in done:
            d.set(x, h - 1, z, stairs(material, opposite(side), top=True))
    return done


def window(d, turn, y, radius, wide, glass, frame=None, depth=2.2, band=.45):
    """A round window in a round wall: every full block of the wall around this spot, `radius` from the mast."""
    out = (math.sin(turn * 2 * math.pi), math.cos(turn * 2 * math.pi))
    for x in range(S):
        for z in range(S):
            along = (x - C) * out[0] + (z - C) * out[1]
            across = (x - C) * out[1] - (z - C) * out[0]
            if along < radius - depth or along > radius + depth:
                continue
            for h in range(math.floor(y - wide - 2), math.ceil(y + wide + 2) + 1):
                far = math.hypot(across, h - y)
                block = d.get(x, h, z)
                if block in (None, "air") or family(split(block)[0]) not in ("full", "stairs"):
                    continue
                if far <= wide:
                    d.set(x, h, z, glass)
                elif frame and far <= wide + band:
                    d.set(x, h, z, frame)


def trail(d, x, y, z, length, kind="berries"):
    """A plant that hangs down from layer y, as far as there is room."""
    room = 0
    while room < length and y - room >= LOW and empty(d, x, y - room, z):
        room += 1
    for i in range(room):
        last = i == room - 1
        if kind == "berries":
            lit = str(d.random.random() < (.6 if last else .3)).lower()
            d.set(x, y - i, z, f"cave_vines[berries={lit}]" if last else f"cave_vines_plant[berries={lit}]")
        elif kind == "leaves":
            d.set(x, y - i, z, d.random.choice(("azalea_leaves", "azalea_leaves", "flowering_azalea_leaves")) + "[persistent=true]")
        elif kind == "moss":
            d.set(x, y - i, z, f"pale_hanging_moss[tip={str(last).lower()}]")
        elif kind == "chain":
            d.set(x, y - i, z, CHAIN)
    return room


def fall(d, x, y, z, length, kind="berries"):
    """Moss that has grown over an edge, with a plant hanging from it. Leaves could not hold one."""
    if 0 <= x < S and 0 <= z < S and empty(d, x, y, z):
        d.set(x, y, z, "moss_block")
        trail(d, x, y - 1, z, length, kind)


def overgrow(d, y, r, chance, longest, skip=lambda x, z: False, kind="berries", bushes=.35):
    """Lets an edge of radius r on layer y disappear under plants: bushes on top of it, moss over it, long trails below."""
    inside = set(cells(r))
    for x, z in rim(inside):
        if skip(x, z):
            continue
        if d.random.random() < bushes and empty(d, x, y + 1, z) and family(split(d.get(x, y, z) or "air")[0]) == "full":
            d.set(x, y + 1, z, d.random.choice(("azalea_leaves", "flowering_azalea_leaves", "wood_leaves")) + "[persistent=true]")
        for a, b in SIDES.values():
            if (x + a, z + b) not in inside and d.random.random() < chance:
                fall(d, x + a, y - (d.random.random() < .5), z + b, d.random.randint(longest // 4, longest), kind)


def drape(d, where, low, high, chance, longest, skip=lambda x, z: False, kind="berries"):
    """Long plants from an overhang: under the lowest block between these layers in each of these columns."""
    for x, z in where:
        if skip(x, z) or d.random.random() > chance:
            continue
        for y in range(low, high + 1):
            if not empty(d, x, y, z):
                if split(d.get(x, y, z))[0].split("_")[0] in ("trim", "wall", "roof", "accent", "foundation", "wood", "moss", "paving"):
                    d.set(x, y, z, "moss_block")
                    trail(d, x, y - 1, z, d.random.randint(max(1, longest // 4), longest), kind)
                break


def glow(d, low, high, r, count, phase=0.0, lamp=LAMP):
    """Lamps in an underside, for whoever looks up: the lowest block between these layers, at so many places on a circle."""
    for k in range(count):
        x, z = spot(r, phase + k / count)
        for y in range(low, high + 1):
            if not empty(d, x, y, z):
                if split(d.get(x, y, z))[0].split("_")[0] in ("trim", "wall", "roof", "accent", "foundation"):
                    d.set(x, y, z, lamp)
                break


def put(d, things):
    """Furniture: (x, y, z, block). Complains if something is there already."""
    for x, y, z, block in things:
        if not empty(d, x, y, z):
            print(f"  taken: {x},{y},{z} has {d.get(x, y, z)}, no room for {block}")
        else:
            d.set(x, y, z, block)


def show(d, *layers):
    """Prints layers as letters, for finding room for furniture."""
    for y in layers:
        print(f"-- {y}   " + "".join(f"{x % 10}" for x in range(S)))
        for z in range(S):
            row = ""
            for x in range(S):
                b = d.get(x, y, z)
                row += "." if b in (None, "air") else split(b)[0][0].upper() if family(split(b)[0]) == "full" else "/" if family(split(b)[0]) == "stairs" else split(b)[0][0]
            print(f"   {z:3}   {row}")


def finish(d, *layers):
    """Below the level of the bridge there is no earth, only the cavern."""
    for x in range(S):
        for z in range(S):
            for y in range(LOW, 1):
                if d.get(x, y, z) is None:
                    d.set(x, y, z, "air")
    if layers and "-v" in sys.argv:
        reach(d, *layers)
    d.save()


def reach(d, *layers):
    """For finding out where a walker gets stuck: prints + where the check can stand."""
    from check import Walker
    walker = Walker(d)
    seen = walker.walk([(C, feet, S - 1) for feet in (2, 3, 1) if walker.stands(C, feet, S - 1)])
    for y in layers:
        print(f"-- standing on {y}")
        for z in range(S):
            print("   " + "".join("+" if any((x, f, z) in seen for f in (y * 2 + 1, y * 2 + 2)) else "o" if any(walker.stands(x, f, z) for f in (y * 2 + 1, y * 2 + 2)) else "." for x in range(S)))
