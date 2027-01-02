"""Shared by everything that stands at the dam, and by the village under its lake. Saves nothing."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import SIDES, opposite, slab, stairs

BLUE, WHITE, PALE, GREY, STEEL = "light_blue_concrete", "white_concrete", "light_gray_concrete", "gray_concrete", "polished_deepslate"
BRASS, LAMP, BARS, TUBE = "waxed_cut_copper", "redstone_lamp", "iron_bars", "polished_basalt"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def ladder(facing):
    return f"ladder[facing={facing}]"


def shutter(facing, material="wood", half="bottom"):
    """An open trapdoor that lies flat against the block behind it."""
    return f"{material}_trapdoor[facing={facing},half={half},open=true]"


def wheel(facing):
    """A hand wheel as people know it from valves, on the wall behind it."""
    return f"iron_trapdoor[facing={facing},half=bottom,open=true]"


def face(d, side, plane):
    """A pen for one façade: put(along, layer, out, block), where out 0 is the plane and 1 stands before it."""
    dx, dz = SIDES[side]
    if dx:
        return lambda a, y, out, block: d.set(plane + dx * out, y, a, block)
    return lambda a, y, out, block: d.set(a, y, plane + dz * out, block)


def ends(side):
    return ("north", "south") if SIDES[side][0] else ("west", "east")


def window(d, side, plane, a1, a2, y1, y2, arch=True, sill=True, bars=5, glass="glass_pane", deep=1, frame="trim"):
    """An opening in the outer skin, the glass `deep` blocks behind it. With `arch` its top is round."""
    put = face(d, side, plane)
    low, high = ends(side)
    middle, half = (a1 + a2) / 2, (a2 - a1 + 1) / 2
    for a in range(a1, a2 + 1):
        crown = y2 if not arch else round(y2 - half + math.sqrt(max(0, half ** 2 - (a - middle) ** 2)))
        for y in range(y1, crown + 1):
            for out in range(0, deep):
                put(a, y, -out, "air")
            put(a, y, -deep, BARS if bars and (y - y1) % bars == bars - 1 else glass)
        if arch and crown < y2 and half >= 2:
            put(a, crown, 0, stairs(frame, low if a < middle else high, top=True))
        if sill:
            put(a, y1 - 1, 0, frame)
            put(a, y1 - 1, 1, slab(frame, top=True))


def cornice(d, side, plane, a1, a2, y, material="trim"):
    put = face(d, side, plane)
    for a in range(min(a1, a2), max(a1, a2) + 1):
        put(a, y, 1, stairs(material, opposite(side), top=True))


def ring(d, cx, cz, y1, y2, inner, outer, block):
    """Every block whose middle lies between these distances from the axis, on all these layers."""
    for x in range(math.floor(cx - outer), math.ceil(cx + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(x - cx, z - cz) <= outer:
                for y in range(y1, y2 + 1):
                    d.set(x, y, z, block)


def vault(d, x1, x2, z1, z2, y, rise, block="roof", material="roof"):
    """A roof like a flat barrel along x, one block thick or a little more. Returns the layer of its underside for each z."""
    middle, half = (z1 + z2) / 2, (z2 - z1) / 2 + 0.5
    radius = (half ** 2 + rise ** 2) / (2 * rise)
    halves = {z: max(1, round(2 * (math.sqrt(radius ** 2 - (z - middle) ** 2) - radius + rise))) for z in range(z1, z2 + 1)}
    under = {}
    for z, h in halves.items():
        outer = halves.get(z - 1 if z < middle else z + 1, 0)
        low = max(0, min(outer // 2, (h - 1) // 2))
        for up in range(low, h // 2):
            d.box(x1, y + up, z, x2, y + up, z, block)
        if h % 2:
            d.box(x1, y + h // 2, z, x2, y + h // 2, z, slab(material))
            if h // 2 - 1 >= 0 and low >= h // 2:
                d.box(x1, y + h // 2 - 1, z, x2, y + h // 2 - 1, z, block)
                low = h // 2 - 1
        under[z] = y + low
    return under


def seat(d, x, y, z, facing, material="wood"):
    """A chair. `facing` is where the sitter looks."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(d, x, y, z, top="wood_pressure_plate", leg="wood_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)
