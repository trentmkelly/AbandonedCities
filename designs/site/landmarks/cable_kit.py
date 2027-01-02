"""Shared by everything along the ropeway in the mountains: its colours, its cabins, its ropes. Saves nothing."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, opposite, slab, stairs

RED, CREAM = "red_concrete", "smooth_sandstone"
STEEL, DARK, TUBE, PALE = "polished_deepslate", "gray_concrete", "polished_basalt", "light_gray_concrete"
LAMP, BARS, GLASS, BRASS = "redstone_lamp", "iron_bars", "glass_pane", "waxed_cut_copper"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"
# How far a cabin's floor hangs below its rope
HANG = 10


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def rod(axis):
    return f"{TUBE}[axis={axis}]"


def ladder(facing):
    """`facing` is the side people climb on; what holds it is behind."""
    return f"ladder[facing={facing}]"


def flap(material, facing, half="bottom"):
    """An open trapdoor, upright against the block behind it."""
    return f"{material}_trapdoor[facing={facing},half={half},open=true]"


def button(facing, material="polished_blackstone"):
    return f"{material}_button[face=wall,facing={facing}]"


def turn(side, by=1):
    return ORDER[(ORDER.index(side) + by) % 4]


def pen(d, side, plane):
    """For one façade: put(along, layer, out, block), where out 0 is the plane and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def window(d, side, plane, a1, a2, y1, y2, mullion=0, sill="trim", glass=GLASS, head=None):
    put = pen(d, side, plane)
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            put(a, y, 0, "wood" if mullion and (a - a1) % mullion == mullion - 1 and a < a2 else glass)
        if sill:
            put(a, y1 - 1, 1, slab(sill, top=True))
        if head:
            put(a, y2 + 1, 1, slab(head, top=True))


def sheet(d, x1, x2, z1, z2, height, block="roof", thick=2, full=None):
    """A roof that follows height(x, z), the layer of its upper face, in steps of half a block. `thick` is in halves."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            top = height(x, z)
            if top is None:
                continue
            top = math.floor(top * 2 + 0.5)
            halves = set(range(top - thick, top))
            for y in {half // 2 for half in halves}:
                low, high = 2 * y in halves, 2 * y + 1 in halves
                d.set(x, y, z, (full or block) if low and high else slab(block, top=high))


def under(height, x, z, thick=2):
    """The highest whole layer below such a roof."""
    return (math.floor(height(x, z) * 2 + 0.5) - thick) // 2 - 1


def peaks(put, a, y, big=True, back=RED, body=CREAM, snow="white_concrete", flip=False, out=0):
    """The company's sign: a mountain with two peaks. 11 wide and 6 high, or 7 by 4."""
    rows = [".....s.....", "....sss....", ".s..bbb.s..", "sssbbbbsss.", "bbbbbbbbbbb"] if big else ["....s..", ".s.sbs.", "sbsbbbs", "bbbbbbb"]
    if big:
        rows = [".......s...", "......sss..", ".s...sbbs..", "sss.sbbbbs.", "bbbsbbbbbbb"]
    for i, row in enumerate(rows):
        for j, each in enumerate(reversed(row) if flip else row):
            block = {"s": snow, "b": body, ".": back}[each]
            if block:
                put(a + j, y + len(rows) - 1 - i, out, block)


def telescope(d, x, y, z, facing, step=True):
    """A coin telescope, with a step for children. It looks towards `facing`."""
    dx, dz = SIDES[facing]
    d.set(x, y, z, "polished_deepslate_wall")
    d.set(x, y + 1, z, f"lightning_rod[facing={facing}]")
    if step:
        d.set(x - dx, y, z - dz, slab("trim"))


def seat(d, x, y, z, back, material="wood"):
    """A chair with its back towards `back`."""
    d.set(x, y, z, stairs(material, back))


def cabin(d, cx, y, cz, body=RED, band=CREAM, trim="smooth_sandstone", door=None, wood="mangrove", hatch=False, gate="west", rope=True):
    """A cabin with its floor on layer y, 5 wide and 9 long, hanging from a rope above its middle on layer y + 10.
    It is empty inside, x cx-1 to cx+1 and z cz-3 to cz+3. `gate` is the side with the door, `door` whether that is open."""
    for x in range(-2, 3):
        for z in range(-4, 5):
            corner = abs(x) == 2 and abs(z) == 4
            if corner:
                continue
            at = cx + x, cz + z
            edge = abs(x) == 2 or abs(z) == 4
            post = abs(x) == 2 and z in (-3, 0, 3) or abs(z) == 4 and abs(x) == 1
            d.set(at[0], y, at[1], body if edge else "smooth_stone" if (x + z) % 2 else PALE)
            if edge:
                d.set(at[0], y + 1, at[1], band)
                for up in (2, 3):
                    d.set(at[0], y + up, at[1], body if post and abs(x) == 2 and (z or hatch) else "glass")
            else:
                d.box(at[0], y + 1, at[1], at[0], y + 3, at[1], "air")
            d.set(at[0], y + 4, at[1], body if edge else band)
            if abs(x) < 2 and abs(z) < 4:
                d.set(at[0], y + 5, at[1], slab(trim))
    for z in (-2, 2):                                                # Roller housings on the roof, lamps in the ceiling
        d.set(cx, y + 4, cz + z, LAMP)
    for z, side in ((-4, "north"), (4, "south")):
        d.set(cx, y, cz + z, LAMP)                                   # Headlight, and a bumper on each side of it
        for x in (-1, 1):
            d.set(cx + x, y, cz + z, stairs(trim, opposite(side), top=True))
    side = -2 if gate == "west" else 2                               # Two doors that slide apart
    for z, hinge in ((-2, "right"), (-1, "left")) if gate == "west" else ((-2, "left"), (-1, "right")):
        d.door(cx + side, y + 1, cz + z, opposite(gate), wood, hinge, open=bool(door))
    # The hanger: a bow with a ladder on its back, and the carriage that runs on the rope
    d.box(cx, y + 5, cz - 1, cx, y + 5, cz + 1, STEEL)
    d.box(cx, y + 6, cz, cx, y + 8, cz, body)
    for s, way in ((-1, "south"), (1, "north")):
        d.set(cx, y + 6, cz + s, stairs(trim, way))
        d.set(cx, y + 8, cz + s, stairs(trim, way, top=True))
    d.box(cx, y + 9, cz - 3, cx, y + 9, cz + 3, body)
    for s, way in ((-3, "south"), (3, "north")):
        d.set(cx, y + 9, cz + s, stairs(trim, way, top=True))
    for z in (-3, -1, 1, 3) if not hatch else (-3, -2, 2, 3):
        for s, way in ((-1, "west"), (1, "east")):
            d.set(cx + s, y + 9, cz + z, "grindstone[face=wall,facing=" + way + "]")
    if rope:
        d.box(cx, y + HANG, cz - 2, cx, y + HANG, cz + 2, chain("z"))
    if hatch:                                                        # Up through the roof to the rope
        for up in range(5, 10):
            d.set(cx + 1, y + up, cz, ladder("east"))
        for up in (1, 2, 3):
            d.set(cx + 1, y + up, cz, ladder("west"))
        d.box(cx + 2, y + 1, cz, cx + 2, y + 4, cz, body)
        d.set(cx + 1, y + 4, cz, flap(wood, "west"))


def bullwheel(d, cx, y, cz, radius, rim=RED, tyre=STEEL, spokes=8, hub=BRASS, deep=1):
    """A great wheel that lies flat. Spokes of iron, a rim with a tyre."""
    r = math.ceil(radius)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z)
            if far > radius + 0.01:
                continue
            angle = math.atan2(z, x)
            near = round(angle / (2 * math.pi / spokes)) * 2 * math.pi / spokes
            off = abs(far * math.sin(angle - near))
            block = tyre if far > radius - 1 else rim if far > radius - 2 and radius > 4 else hub if far < 1.5 else rim if off < 0.55 else None
            for up in range(deep):
                d.set(cx + x, y + up, cz + z, block)


def sheave(d, x, y, z, radius, rim=RED, tyre=STEEL, hub=BRASS):
    """A great wheel that stands upright and turns towards north and south."""
    for a in range(-radius, radius + 1):
        for b in range(-radius, radius + 1):
            far = math.hypot(a, b)
            if far <= radius + 0.35:
                d.set(x, y + b, z + a, tyre if far > radius - 0.7 else hub if far < 0.5 else rim if a == 0 or b == 0 or abs(a) == abs(b) else None)


def weight(d, x1, y1, z1, x2, y2, z2):
    """A counterweight: concrete in a cage of steel."""
    def block(x, y, z):
        edge = (x in (x1, x2)) + (z in (z1, z2))
        return STEEL if y in (y1, y2) or edge == 2 else RED if y == (y1 + y2) // 2 else PALE
    d.box(x1, y1, z1, x2, y2, z2, block)


def bin(d, x, y, z):
    d.set(x, y, z, "cauldron")


def planter(d, x, y, z, plant="spruce_sapling"):
    d.set(x, y, z, "potted_" + plant)


def steps(d, x, y, z, facing, rise, material="polished_andesite", under=True, clear=4):
    """A flight one block wide that may lie below the ground, where whatever is not drawn is earth: it leaves air over its steps."""
    dx, dz = SIDES[facing]
    for i in range(rise):
        for up in range(1, clear + 1):
            if d.get(x + dx * i, y + i + up, z + dz * i) is None or y + i + up <= 0:
                d.set(x + dx * i, y + i + up, z + dz * i, "air")
    for i in range(rise):
        d.set(x + dx * i, y + i, z + dz * i, stairs(material, facing))
        if under and i:
            d.set(x + dx * i, y + i - 1, z + dz * i, stairs(material, opposite(facing), top=True))
