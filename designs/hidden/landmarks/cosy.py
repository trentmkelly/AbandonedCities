"""Furniture, windows, roofs and greenery that the homes in this folder share. Draws nothing itself.

`facing` is the side somebody looks towards: out of a window, from a chair, away from the wall a cupboard stands against.
Finish with `finish(d, ...)` instead of `d.save()`: it also finds water that would run out, plants without soil, hanging things without
a hook, chests that cannot open, and places nobody can reach. Where a lantern hangs from a floor or a flat roof, it sets a lamp into the ceiling above it.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kit import NOT_FULL, ORDER, SIDES, Design, log, opposite, slab, split, stairs

LAMP = "waxed_copper_bulb[lit=true]"
PLANTS = ["short_grass", "fern", "short_grass", "torchflower", "azalea", "short_grass", "flowering_azalea", "orange_tulip", "fern"]
LEAVES, BLOSSOM = "azalea_leaves[persistent=true]", "flowering_azalea_leaves[persistent=true]"


def step(x, z, side, by=1):
    return x + SIDES[side][0] * by, z + SIDES[side][1] * by


def right(side):
    return ORDER[(ORDER.index(side) + 1) % 4]


def left(side):
    return ORDER[(ORDER.index(side) + 3) % 4]


# ---- Roofs

def vaulted(d, heights, y, block="roof", edge="roof"):
    """A thin curved roof. `heights` maps (x, z) to its height above the bottom of layer y, in blocks; rounded to halves."""
    halves = {at: max(1, round(h * 2)) for at, h in heights.items()}
    for (x, z), n in halves.items():
        low = min([n] + [halves.get(step(x, z, side), n) for side in ORDER])
        for up in range(low // 2, n // 2):
            d.set(x, y + up, z, block)
        d.set(x, y + n // 2 if n % 2 else y + n // 2 - 1, z, slab(edge) if n % 2 else block)


def cap(d, cx, y, cz, radius, height, block="roof", edge="roof", reach=None):
    """A shallow dome standing on layer y, which may stop short of the ground at `reach`."""
    around = [(x, z) for x in range(d.size) for z in range(d.size)]
    vaulted(d, {(x, z): height * math.sqrt(max(0, 1 - (math.hypot(x - cx, z - cz) / radius) ** 2)) for x, z in around
                if math.hypot(x - cx, z - cz) <= (reach or radius - .1)}, y, block, edge)


def gable(d, cells, y, block="wall"):
    """Fills the wall under a curved roof, from layer y up to where the roof begins."""
    for x, z in cells:
        for up in range(y, 14):
            if d.get(x, up, z) is not None:
                break
            if any(d.get(x, higher, z) is not None for higher in range(up, 14)):
                d.set(x, up, z, block)


def rings(d, cx, cz, y, steps, block="roof", edge="roof"):
    """A dome in even rings on layer y: `steps` lists radius and height, from the eaves to the crown. Radii that look round: 1.1, 1.5, 2.3, 3.7, 4.6, 5.6."""
    vaulted(d, {at: h for r, h in sorted(steps, reverse=True) for at in disc(cx, cz, r)}, y, block, edge)


def parapet(d, cells, y, block="wall", cope="roof"):
    """A low wall with a copper edge along the rim of a set of roof cells."""
    rim = [(x, z) for x, z in cells if any((x + a, z + b) not in cells for a in (-1, 0, 1) for b in (-1, 0, 1))]
    for x, z in rim:
        d.set(x, y, z, block)
        if cope:
            d.set(x, y + 1, z, slab(cope))
    return rim


def rect(x1, z1, x2, z2, cut=0):
    """The cells of a rectangle, its corners cut by some blocks."""
    return {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if min(x - x1, x2 - x) + min(z - z1, z2 - z) >= cut}


def disc(cx, cz, radius):
    return {(x, z) for x in range(math.floor(cx - radius), math.ceil(cx + radius) + 1) for z in range(math.floor(cz - radius), math.ceil(cz + radius) + 1)
            if math.hypot(x - cx, z - cz) <= radius + .01}


def rim(cells):
    """The cells of a plan that its walls stand on."""
    return {(x, z) for x, z in cells if any((x + a, z + b) not in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def fill(d, cells, y1, y2, block):
    for x, z in cells:
        for y in range(y1, y2 + 1):
            d.set(x, y, z, block)


# ---- Walls

def arch(d, x, y, z, side, width=3, material="trim"):
    """Rounds the upper corners of an opening. x, y, z is the middle of its top row, `side` the way it looks."""
    across = right(side)
    for way in (across, opposite(across)):
        a, b = step(x, z, way, width // 2)
        d.set(a, y, b, stairs(material, way, top=True))


def round_window(d, x, y, z, side, glass="orange_stained_glass_pane", material="trim"):
    """Three by three, with rounded corners. x, y, z is its middle."""
    across = right(side)
    for a in (-1, 0, 1):
        bx, bz = step(x, z, across, a)
        for b in (-1, 0, 1):
            d.set(bx, y + b, bz, stairs(material, across if a > 0 else opposite(across), top=b > 0) if a and b else glass)


def window(d, x, y, z, side, height=1, glass="yellow_stained_glass_pane", shutter=None, sill="trim", box=None):
    """One block wide, with a sill or a box of plants below it on the outside."""
    ox, oz = step(x, z, side)
    for up in range(height):
        d.set(x, y + up, z, glass)
    if shutter:
        for way in (right(side), left(side)):
            sx, sz = step(ox, oz, way)
            for up in range(height):
                d.set(sx, y + up, sz, f"{shutter}_trapdoor[facing={side},half=bottom,open=true]")
    if box:
        d.set(ox, y - 1, oz, "grass")
        d.set(ox, y, oz, box)
    elif sill:
        d.set(ox, y - 1, oz, slab(sill, top=True))


def rolling_door(d, x, y, z, side):
    """The disc of stone that can be rolled in front of a doorway, three by three, seen from `side`. x, y, z is its lowest middle block."""
    round_window(d, x, y + 1, z, side, "trim")
    d.set(x, y + 1, z, "waxed_chiseled_copper")


def column(d, x, z, y1, y2, shaft="trim", capital="trim", sides=ORDER):
    """A heavy column whose capital spreads like the leaves of a fern."""
    d.box(x, y1, z, x, y2, z, shaft)
    for side in sides:
        a, b = step(x, z, side)
        if d.get(a, y2, b) is None:
            d.set(a, y2, b, stairs(capital, opposite(side), top=True))


# ---- Green

def vines(d, x, y, z, length, every=2):
    """Glow berries that hang from the block above layer y, stopping where something is in the way."""
    n = 0
    while n < length and y - n > 0 and d.get(x, y - n, z) is None:
        n += 1
    for i in range(n):
        d.set(x, y - i, z, ("cave_vines" if i == n - 1 else "cave_vines_plant") + f"[berries={str((i + x + z) % every == 0).lower()}]")


def bed_of(d, x, y, z, some=PLANTS, chance=.75):
    """A plant or nothing on moss that lies on layer y."""
    if d.get(x, y + 1, z) is None and d.random.random() < chance:
        d.set(x, y + 1, z, d.random.choice(some))


def planter(d, x, y, z, length=0, plant=None):
    """A box of moss on layer y with something growing in it, and berries hanging below if there is room."""
    d.set(x, y, z, "grass")
    d.set(x, y + 1, z, plant or d.random.choice([LEAVES, BLOSSOM, "azalea", "flowering_azalea", "fern"]))
    if length:
        vines(d, x, y - 1, z, length)


def bush(d, x, y, z, leaves=LEAVES):
    d.set(x, y, z, leaves)


# ---- Furniture

def seat(d, x, y, z, facing, material="wood"):
    """A chair or part of a bench; whoever sits on it looks towards `facing`."""
    d.set(x, y, z, stairs(material, opposite(facing)))


def table(d, x, y, z, top=None, material="wood"):
    d.set(x, y, z, slab(material, top=True))
    if top:
        d.set(x, y + 1, z, top)


def candles(n=3, colour=""):
    return f"{colour + '_' if colour else ''}candle[candles={n},lit=true]"


def shelf(d, x, y, z, facing, wood="bamboo"):
    d.set(x, y, z, f"{wood}_shelf[facing={facing}]")


def books(d, x, y, z, facing, some=(0, 1, 3, 4)):
    d.set(x, y, z, "chiseled_bookshelf[" + ",".join([f"facing={facing}"] + [f"slot_{i}_occupied={str(i in some).lower()}" for i in range(6)]) + "]")


def pot(d, x, y, z, facing="south"):
    d.set(x, y, z, f"decorated_pot[facing={facing}]")


def rug(d, x1, z1, x2, z2, y, colours=("orange", "brown"), weave="rings"):
    """A woven mat of carpets: rings, stripes along x, or checks. Leaves out what is already taken."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if d.get(x, y, z) is None:
                n = min(x - x1, x2 - x, z - z1, z2 - z) if weave == "rings" else z - z1 if weave == "stripes" else x + z
                d.set(x, y, z, colours[n % len(colours)] + "_carpet")


def hanging_lamp(d, x, y, z, chain=1, lamp="lantern[hanging=true]"):
    """A lantern on a chain from the ceiling; y is the first layer below it."""
    for i in range(chain):
        d.set(x, y - i, z, "waxed_copper_chain[axis=y]")
    d.set(x, y - chain, z, lamp)


def climb(d, x, y, z, facing, rise=4, roof=99, **more):
    """A flight of stairs like d.flight that leaves everything from layer `roof` up as it is."""
    kept = {at: block for at, block in d.blocks.items() if at[1] >= roof}
    d.flight(x, y, z, facing, rise, **more)
    d.blocks.update(kept)


def smoke(d, x, z, y1, y2, block="accent"):
    """A chimney with a fire below it that has not gone out."""
    d.box(x, y1, z, x, y2, z, block)
    d.set(x, y2 + 1, z, "campfire[facing=south,lit=true,signal_fire=false]")


def tapestry(d, x, y, z, facing, colour="orange"):
    """A woven cloth on the wall behind it, two high. y is its upper half."""
    d.set(x, y, z, f"{colour}_wall_banner[facing={facing}]")


def flap(d, x, y, z, facing, material="wood", open=True, half="bottom"):
    """A trapdoor. Open, it stands against the side of its place opposite `facing`."""
    d.set(x, y, z, f"{material}_trapdoor[facing={facing},half={half},open={str(open).lower()}]")


def stove(d, x, y, z, facing, kettle=True):
    """A lit stove, and on it a kettle that is still warm."""
    d.set(x, y, z, f"smoker[facing={facing},lit=true]")
    if kettle:
        d.set(x, y + 1, z, "water_cauldron[level=2]")


def washing(d, x1, z1, x2, z2, y, colours):
    """Washing between two poles, on lines a block and a half above the roof. Runs along x or z."""
    axis = "x" if z1 == z2 else "z"
    places = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)]
    for i, (x, z) in enumerate(places):
        if i in (0, len(places) - 1):
            d.box(x, y, z, x, y + 1, z, "wood_fence")
        else:
            d.set(x, y, z, f"{colours[i % len(colours)]}_banner[rotation={0 if axis == 'x' else 4}]")


# ---- The end

SOIL = re.compile(r"^(grass|moss_block|dirt|rooted_dirt|coarse_dirt|podzol|mud|farmland|grass_block|clay)")
GROWS = re.compile(r"^(short_grass|fern|torchflower|azalea|flowering_azalea|.*_tulip|dandelion|poppy|wildflowers|pink_petals|bush|sweet_berry_bush|allium|firefly_bush|oxeye_daisy|tall_grass|large_fern)$")
CROPS = re.compile(r"^(wheat|carrots|potatoes|beetroots)$")
HANGS = re.compile(r"^(cave_vines|cave_vines_plant|spore_blossom|hanging_roots)$")


def full(d, x, y, z):
    block = d.get(x, y, z)
    if block is None:
        return y <= 0
    return not NOT_FULL.search(split(block)[0]) and not re.search(r"_fence$|_wall$|_pane$|_bars$|_gate$|leaves$|flower|azalea$|torch|cave_vines|carpet|candle|spore|roots$|lichen|chain", split(block)[0])


def lint(d, spots):
    from check import Walker
    wrong = []
    for (x, y, z), block in sorted(d.blocks.items()):
        name, state = split(block)
        below, above = split(d.get(x, y - 1, z) or ("grass" if y <= 1 else "air"))[0], d.get(x, y + 1, z)
        if name == "water":
            for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                at = (x + a, y + b, z + c)
                if not (0 <= at[0] < d.size and 0 <= at[2] < d.size) or d.get(*at) != "water" and not full(d, *at):
                    wrong.append(f"water at {(x, y, z)} runs out to {at}")
        if GROWS.search(name) and not SOIL.search(below):
            wrong.append(f"{name} at {(x, y, z)} grows on {below}")
        if CROPS.search(name) and below != "farmland":
            wrong.append(f"{name} at {(x, y, z)} grows on {below}")
        if HANGS.search(name) or "hanging=true" in block or name in ("cave_vines",):
            hook = split(above or "air")
            good = full(d, x, y + 1, z) or hook[0].endswith("_slab") and hook[1].get("type") == "bottom" or name.startswith("cave_vines") and hook[0] == "cave_vines_plant"
            if name.endswith("lantern"):
                good = good or bool(re.search(r"chain$|_fence$|_wall$", hook[0]))
            if not good:
                wrong.append(f"{name} at {(x, y, z)} hangs from {hook[0]}")
        if name.endswith("_carpet") and below == "air":
            wrong.append(f"{name} at {(x, y, z)} lies on nothing")
        if re.search(r"^(potted_|flower_pot|decorated_pot|cake)|candle$|_banner$", name) and not name.endswith("wall_banner") and below == "air":
            wrong.append(f"{name} at {(x, y, z)} stands on nothing")
        if name.startswith("loot:") and full(d, x, y + 1, z):
            wrong.append(f"the chest at {(x, y, z)} cannot open")
        if name == "ladder" and not full(d, *(lambda s: (s[0], y, s[1]))(step(x, z, opposite(state["facing"])))):
            wrong.append(f"ladder at {(x, y, z)} has no wall")
        if name.endswith("_wall_banner") and not d.get(*(lambda s: (s[0], y, s[1]))(step(x, z, opposite(state["facing"])))):
            wrong.append(f"{name} at {(x, y, z)} has no wall")
    walker = Walker(d)
    front = [(x, feet, d.size - 1) for x in range(d.entrance - 2, d.entrance + 3) for feet in (2, 3, 1) if walker.stands(x, feet, d.size - 1)]
    reached = {(x, feet // 2, z) for x, feet, z in walker.walk(front)}
    for (x, y, z), block in sorted(d.blocks.items()):
        if block.startswith(("loot:", "life:")) or "part=foot" in block:
            if not any((x + a, y + b, z + c) in reached for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)):
                wrong.append(f"nobody gets to {block} at {(x, y, z)}")
    for name, (x, y, z) in spots.items():
        if (x, y, z) not in reached:
            near = sorted(at for at in reached if abs(at[0] - x) + abs(at[1] - y) + abs(at[2] - z) < 4)[:4]
            wrong.append(f"nobody gets to the {name} at {(x, y, z)}; near it {near}")
    return wrong


def finish(d, **spots):
    """Looks for what check.py does not, then saves. `spots` names places, x, y, z of somebody's feet, that must be reached on foot."""
    d.blocks = {at: block for at, block in d.blocks.items() if block is not None}
    for (x, y, z), block in list(d.blocks.items()):         # their ordinary lamps go out with the sun, lanterns do not
        if block == "lantern[hanging=true]" and (d.get(x, y + 1, z) in ("floor", "flat_roof") or d.get(x, y + 1, z) == d.get(x, y + 2, z) == "grass"):
            d.set(x, y + 1, z, LAMP)
    for each in lint(d, spots):
        print("COSY:", each)
    d.save()
