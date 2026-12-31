"""What the six tall homes along the streets share: round plans, soft edges, winding stairs and furniture made for longer legs.
Draws nothing itself. Cells are sets of (x, z). `facing` is the side somebody looks towards, or away from the wall a thing stands against.
Finish with `finish(d, ...)` instead of `d.save()`: it also finds what hangs, lies or stands on nothing, and places nobody can reach.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import NOT_FULL, ORDER, SIDES, Design, log, opposite, slab, split, stairs

CHAIN = "iron_chain[axis=y]"
MIRROR = "light_blue_stained_glass"


def rod(way="up"):
    return f"end_rod[facing={way}]"


def step(x, z, side, by=1):
    return x + SIDES[side][0] * by, z + SIDES[side][1] * by


def right(side):
    return ORDER[(ORDER.index(side) + 1) % 4]


def left(side):
    return ORDER[(ORDER.index(side) + 3) % 4]


def disc(cx, cz, radius):
    """Looks round at 1.1, 1.5, 2.3, 2.9, 3.7, 4.6, 5.1, 5.6 and 6.4."""
    return {(x, z) for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1) for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1)
            if math.hypot(x - cx, z - cz) <= radius + .01}


def rect(x1, z1, x2, z2, cut=0):
    return {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if min(x - x1, x2 - x) + min(z - z1, z2 - z) >= cut}


def rim(cells):
    return {(x, z) for x, z in cells if any(step(x, z, side) not in cells for side in ORDER)}


def fill(d, cells, y1, y2, block):
    for x, z in cells:
        for y in range(y1, y2 + 1):
            d.set(x, y, z, block)


def side_of(x, z, cx, cz):
    dx, dz = x - cx, z - cz
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


# ---- Bodies whose plan changes with every layer

def shell(d, body, block, floors=(), floor="floor"):
    """`body` maps a layer to its cells. Whatever touches the open air becomes wall, the rest is hollow, apart from the floors."""
    for y, cells in body.items():
        for x, z in cells:
            near = [step(x, z, side) for side in ORDER]
            if any(at not in cells for at in near) or (x, z) not in body.get(y + 1, ()) or y - 1 in body and (x, z) not in body[y - 1]:
                d.set(x, y, z, block)
            elif y in floors:
                d.set(x, y, z, floor)


def soften(d, body, above="roof", below="trim", keep=lambda x, y, z: True):
    """Lays stairs into the ledges of a body: `above` on top of them, `below` upside down under them."""
    full = {(x, y, z) for y, cells in body.items() for x, z in cells}
    low, high = min(body), max(body)
    for x, y, z in {(x + dx, y, z + dz) for x, y, z in full for dx, dz in SIDES.values()} - full:
        if not (1 <= x < d.size - 1 and 0 <= z < d.size) or not keep(x, y, z) or d.get(x, y, z) is not None:
            continue
        beside = [side for side in ORDER if (step(x, z, side)[0], y, step(x, z, side)[1]) in full]
        if len(beside) > 1 and opposite(beside[0]) in beside:
            continue
        if above and (x, y - 1, z) in full:
            d.set(x, y, z, stairs(above, beside[0]))
        elif below and (x, y + 1, z) in full and y > low:
            d.set(x, y, z, stairs(below, beside[0], top=True))


def upturned(d, x1, z1, x2, z2, y, rise=1, core=None, material="roof"):
    """A roof with a wide flat brim whose corners bend up, steeper towards the middle: `rise` layers for each step inwards. `core(x, z)` says what the
    ceiling below it is made of. Returns its top layer."""
    for x, z in rect(x1, z1, x2, z2):
        near = min(x - x1, x2 - x) + min(z - z1, z2 - z)
        if min(x - x1, x2 - x, z - z1, z2 - z) == 0:
            d.set(x, y, z, material if near < 2 else slab(material, top=True))
            if near == 0:
                d.set(x, y + 1, z, rod())
        else:
            d.set(x, y, z, core(x, z) if core else material)
    i, at = 1, y + 1
    while x1 + i <= x2 - i and z1 + i <= z2 - i:
        a, b, c, e = x1 + i, z1 + i, x2 - i, z2 - i
        for up in range(rise if i > 1 else 1):
            last = up == (rise if i > 1 else 1) - 1
            for x, z in rect(a, b, c, e):
                edge = {"north": z - b, "south": e - z, "west": x - a, "east": c - x}
                side = min(edge, key=edge.get)
                thin = a == c or b == e
                if edge[side] == 0:
                    if thin and last and (a, b) != (c, e) and (x, z) in ((a, b), (c, e)):
                        side = ("north" if (x, z) == (a, b) else "south") if a == c else "west" if (x, z) == (a, b) else "east"
                        d.set(x, at, z, stairs(material, opposite(side)))
                    else:
                        d.set(x, at, z, stairs(material, opposite(side)) if last and not thin else material)
            at += 1
        i += 1
    return at - 1


# ---- Ways up

def wind(d, path, y, material="trim", room=3, roof=99):
    """Winding stairs over a path of cells that touch side by side; the first step lies on layer y. Straight cells climb a block. Two corners after
    each other share one, and a lone corner is a landing. Clears `room` layers above every step, below layer `roof`. Returns the layer of the last step."""
    turns = [0 < i < len(path) - 1 and (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]) != (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(len(path))]
    made, i, at = {}, 0, y - 1
    while i < len(path):
        x, z = path[i]
        if turns[i] and i + 1 < len(path) and turns[i + 1]:
            at += 1
            made[x, at, z] = slab(material)
            made[path[i + 1][0], at, path[i + 1][1]] = slab(material, top=True)
            i += 2
            continue
        if turns[i]:
            made[x, at, z] = slab(material, top=True)
        else:
            at += 1
            a, b = path[i - 1] if i else path[1]
            way = next(side for side in ORDER if step(x, z, side) == ((2 * x - a, 2 * z - b) if i else (a, b)))
            made[x, at, z] = stairs(material, way)
        i += 1
    for x, h, z in made:
        for up in range(1, room + 1):
            if h + up < roof:
                d.blocks.pop((x, h + up, z), None)
    d.blocks.update(made)
    return at


# ---- Walls

def round_window(d, x, y, z, side, glass="purple_stained_glass", frame="trim", centre=None):
    """Three by three, its corners rounded. x, y, z is the middle."""
    across = right(side)
    for a in (-1, 0, 1):
        bx, bz = step(x, z, across, a)
        for b in (-1, 0, 1):
            d.set(bx, y + b, bz, stairs(frame, across if a > 0 else opposite(across), top=b > 0) if a and b else centre if centre and not a and not b else glass)


def flap(d, x, y, z, facing, material="wood", open=True, half="bottom"):
    """A trapdoor. Open, it stands against the side of its cell that lies opposite `facing`."""
    d.set(x, y, z, f"{material}_trapdoor[facing={facing},half={half},open={str(open).lower()}]")


def marks(d, x, z, facing, heights=(1, 2, 3), material="wood"):
    """Somebody was measured here, again and again."""
    for y in heights:
        d.set(x, y, z, f"{material}_button[face=wall,facing={facing}]")


def mirror(d, x, y, z, facing, height=2, cloth=None):
    """A mirror set into a wall, x, y, z being its lowest cell, and perhaps a cloth in front of it."""
    back, front = step(x, z, opposite(facing)), step(x, z, facing)
    for up in range(height):
        d.set(x, y + up, z, MIRROR)
        d.set(back[0], y + up, back[1], "white_concrete")
    if cloth:
        d.set(front[0], y + height - 1, front[1], f"{cloth}_wall_banner[facing={facing}]")


# ---- Furniture of the second age: seats 1 high, tables 2

def chair(d, x, y, z, facing, cushion=None, material="wood"):
    d.set(x, y, z, cushion or slab(material, top=True))
    flap(d, x, y + 1, z, facing, material)


def table(d, x, y, z, top=None, material="wood", leg="wood_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, slab(material, top=True))
    if top:
        d.set(x, y + 2, z, top)


def long_bed(d, x, y, z, head, colour="purple", length=3, sheet="white", material="wood"):
    """From the foot at x, y, z towards `head`. One block high, with a board behind the pillow."""
    for i in range(length):
        a, b = step(x, z, head, i)
        d.set(a, y, b, f"{sheet}_wool" if i == length - 1 else f"{colour}_wool" if i else slab(material, top=True))
    a, b = step(x, z, head, length - 1)
    flap(d, a, y + 1, b, opposite(head), material)


def vessel(d, x, y, z, material="wood"):
    """Water, with a lid on it."""
    d.set(x, y, z, "water_cauldron[level=3]")
    flap(d, x, y + 1, z, "north", material, open=False)


def books(d, x, y, z, facing, some=(0, 1, 3, 4)):
    d.set(x, y, z, "chiseled_bookshelf[" + ",".join([f"facing={facing}"] + [f"slot_{i}_occupied={str(i in some).lower()}" for i in range(6)]) + "]")


def shelf(d, x, y, z, facing, wood="wood"):
    d.set(x, y, z, f"{wood}_shelf[facing={facing}]")


def chorus(d, x, y, z, trunk=0):
    """A flower of this land on its bit of stone."""
    d.set(x, y, z, "end_stone")
    for i in range(trunk):
        d.set(x, y + 1 + i, z, "chorus_plant[down=true,up=true]")
    d.set(x, y + 1 + trunk, z, "chorus_flower[age=5]")


# ---- Furniture of the third age: seats 2 high, tables 3

def high_seat(d, x, y, z, facing, cushion="purple_carpet", material="trim"):
    """Narrow, with a back that ends far above anybody's head."""
    d.set(x, y, z, material + "_wall")
    d.set(x, y + 1, z, slab(material, top=True))
    a, b = step(x, z, opposite(facing))
    if d.get(a, y + 1, b) is None:
        d.box(a, y, b, a, y + 3, b, "wood_fence")
    if cushion:
        d.set(x, y + 2, z, cushion)


def high_table(d, cells, y, legs, material="trim"):
    for x, z in cells:
        d.set(x, y + 2, z, slab(material, top=True))
    for x, z in legs:
        d.box(x, y, z, x, y + 1, z, material + "_wall")


def narrow_bed(d, x, y, z, head, colour="black", sheet="magenta", material="trim"):
    """Four blocks long and one wide."""
    for i in range(4):
        a, b = step(x, z, head, i)
        d.set(a, y, b, material if i in (0, 3) else slab(material, top=True))
        d.set(a, y + 1, b, f"{sheet if i == 3 else colour}_carpet")


# ---- The end

def full(d, x, y, z):
    block = d.get(x, y, z)
    if block is None:
        return y <= 0
    return not NOT_FULL.search(split(block)[0]) and not re.search(r"_fence$|_wall$|_pane$|_bars$|_gate$|leaves$|chorus|carpet|candle|chain", split(block)[0])


def lint(d, spots):
    from check import Walker
    wrong = []
    for (x, y, z), block in sorted(d.blocks.items()):
        name, state = split(block)
        below, above = d.get(x, y - 1, z) or ("end_stone" if y <= 1 else "air"), d.get(x, y + 1, z) or "air"
        if name == "chorus_flower" and split(below)[0] not in ("end_stone", "grass", "chorus_plant"):
            wrong.append(f"{name} at {(x, y, z)} grows on {below}")
        if (name.endswith("_carpet") or re.search(r"^cake|candle$|_plate$|_banner$", name) and not name.endswith("wall_banner")) and below == "air":
            wrong.append(f"{name} at {(x, y, z)} lies on nothing")
        if name.startswith("loot:") and full(d, x, y + 1, z):
            wrong.append(f"the chest at {(x, y, z)} cannot open")
        if name.endswith("_wall_banner") or name == "ladder" or name.endswith("_button") and state.get("face") == "wall":
            a, b = step(x, z, opposite(state["facing"]))
            if not full(d, a, y, b):
                wrong.append(f"{name} at {(x, y, z)} has no wall, only {d.get(a, y, b)}")
        if name == CHAIN.split("[")[0] and state.get("axis") == "y" and above == "air":
            wrong.append(f"chain at {(x, y, z)} hangs from nothing")
        if name == "lamp" and below == above == "air" and not any(d.get(*at) for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1))):
            wrong.append(f"lamp at {(x, y, z)} floats")
    for x, y, z in d.blocks:
        if y > 4 and x in (0, d.size - 1):
            wrong.append(f"{(x, y, z)} stands on the rim")
            break
    walker = Walker(d)
    front = [(x, feet, d.size - 1) for x in range(d.entrance - 2, d.entrance + 3) for feet in (2, 3, 1) if walker.stands(x, feet, d.size - 1)]
    reached = {(x, feet // 2, z) for x, feet, z in walker.walk(front)}
    for (x, y, z), block in sorted(d.blocks.items()):
        if block.startswith("loot:") and not any((x + a, y + b, z + c) in reached for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)):
            wrong.append(f"nobody gets to {block} at {(x, y, z)}")
    for name, (x, y, z) in spots.items():
        if (x, y, z) not in reached:
            near = sorted(at for at in reached if abs(at[0] - x) + abs(at[1] - y) + abs(at[2] - z) < 5)[:5]
            wrong.append(f"nobody gets to the {name} at {(x, y, z)}; near it {near}")
    return wrong


def finish(d, **spots):
    d.blocks = {at: block for at, block in d.blocks.items() if block is not None}
    for each in lint(d, spots):
        print("HOMES:", each)
    d.save()
