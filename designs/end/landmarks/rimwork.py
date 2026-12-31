"""What the winch house, the dry baths, the net loft and three small islets share. Draws nothing by itself."""
import math

from kit import ORDER, SIDES, opposite, slab, stairs

RIGHT = {side: ORDER[(i + 1) % 4] for i, side in enumerate(ORDER)}
LEFT = {side: ORDER[(i + 3) % 4] for i, side in enumerate(ORDER)}
LINK = "polished_andesite"


def step(x, z, side, n=1):
    return x + SIDES[side][0] * n, z + SIDES[side][1] * n


def free(d, x, y, z, block):
    """Only where nothing is."""
    if d.get(x, y, z) is None and 0 <= x < d.size and 0 <= z < d.size:
        d.set(x, y, z, block)


def towards(dx, dz):
    """The side of the middle on which this offset lies."""
    return ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else "south" if dz > 0 else "north"


# ---- Edges

def ring_of(x1, z1, x2, z2):
    """The outermost cells of a rectangle, each with the side it lies on."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                yield x, z, "north" if z == z1 else "south" if z == z2 else "west" if x == x1 else "east"


def under_edge(d, x1, y, z1, x2, z2, material="trim", sides=ORDER):
    """Upside-down stairs around a rectangle: the lip below something that sticks out."""
    for x, z, side in ring_of(x1, z1, x2, z2):
        if side in sides or x == x1 and "west" in sides or x == x2 and "east" in sides:
            d.set(x, y, z, stairs(material, opposite(side), top=True))


def belly(d, x1, z1, x2, z2, y, layers, material="trim", fill=None, slow=1):
    """An upside-down pyramid: the underside of a room that hangs out over nothing. Returns the lowest layer."""
    n = 0
    while n < layers and x1 <= x2 and z1 <= z2:
        if x2 - x1 < 1 or z2 - z1 < 1:
            d.box(x1, y, z1, x2, y, z2, fill or material)
        else:
            d.box(x1, y, z1, x2, y, z2, fill or material)
            under_edge(d, x1, y, z1, x2, z2, material)
        n += 1
        y -= 1
        if n % slow == 0:
            x1, z1, x2, z2 = x1 + 1, z1 + 1, x2 - 1, z2 - 1
        else:
            d.box(x1, y, z1, x2, y, z2, fill or material)
    return y + 1


def strut(d, x, y, z, side, length, material="trim", wide=1):
    """A slanted beam that starts here and climbs outwards, one up for one out."""
    a, b = SIDES[RIGHT[side]]
    for w in range(wide):
        for i in range(length):
            px, pz = step(x + a * w, z + b * w, side, i)
            d.set(px, y + i, pz, stairs(material, side))
            d.set(px, y + i - 1, pz, stairs(material, opposite(side), top=True))


def hat(d, x1, z1, x2, z2, y, material="roof", height=None, horn="end_rod[facing=up]", steep=False, lift=True):
    """A hipped roof whose corners turn up. The rectangle is its eaves. Returns its top layer."""
    i, top = 0, y
    while x1 + i <= x2 - i and z1 + i <= z2 - i and (height is None or i < height):
        a, b, c, e = x1 + i, z1 + i, x2 - i, z2 - i
        h = y + i * (2 if steep else 1)
        if a == c or b == e:
            d.box(a, h, b, c, h, e, material if steep else slab(material))
            top = h
            break
        for x, z, side in ring_of(a, b, c, e):
            if steep:
                d.set(x, h, z, material if i else stairs(material, opposite(side)))
                if i:
                    d.set(x, h + 1, z, stairs(material, opposite(side)))
            else:
                d.set(x, h, z, stairs(material, opposite(side)))
        top = h + (1 if steep and i else 0)
        i += 1
    if height is not None and x1 + i <= x2 - i and z1 + i <= z2 - i:
        d.box(x1 + i, top, z1 + i, x2 - i, top, z2 - i, material)
    under_edge(d, x1, y - 1, z1, x2, z2, material) if False else None
    if lift:
        for x, u in ((x1, 1), (x2, -1)):
            for z, v in ((z1, 1), (z2, -1)):
                d.set(x, y, z, material)
                d.set(x, y + 1, z, slab(material))
                d.set(x + u, y, z, stairs(material, "west" if u > 0 else "east"))
                d.set(x, y, z + v, stairs(material, "north" if v > 0 else "south"))
                if horn:
                    d.set(x, y + 1, z, material)
                    d.set(x, y + 2, z, horn)
    return top


def spire(d, x, y, z, layers=("roof", "trim_wall", "end_rod[facing=up]")):
    for i, block in enumerate(layers):
        d.set(x, y + i, z, block)


# ---- Openings

def round_window(d, x, y, z, side, r=1, glass="magenta_stained_glass", deep=1, ring="trim"):
    """A round window in a wall that faces `side`, around x, y, z. Its frame stands out by half a block, its glass lies `deep` blocks back."""
    a, b = SIDES[RIGHT[side]]
    for w in range(-r - 1, r + 2):
        for h in range(-r - 1, r + 2):
            far = math.hypot(w, h)
            px, pz = x + a * w, z + b * w
            if far <= r + .35:
                d.clear(px, y + h, pz, px, y + h, pz)
                qx, qz = step(px, pz, opposite(side), deep)
                d.set(qx, y + h, qz, glass)
            elif far <= r + 1.3:
                d.set(px, y + h, pz, ring)
    ox, oz = step(x, z, side)
    free(d, ox, y - r - 1, oz, stairs("trim", opposite(side), top=True))


def slit(d, x, y, z, side, tall=3, glass="magenta_stained_glass_pane", sill=True):
    """A narrow window with a sill and a small hood."""
    d.box(x, y, z, x, y + tall - 1, z, glass)
    ox, oz = step(x, z, side)
    if sill:
        free(d, ox, y - 1, oz, stairs("trim", opposite(side), top=True))
        free(d, ox, y + tall, oz, slab("roof"))


# ---- Ways up

def turret_stairs(d, x1, z1, y0, turns, step="trim", core=None):
    """Stairs around the inside of a shaft four wide (x) and five long (z), seven layers for each time around. The whole east side is a landing at
    each floor: y0, y0 + 7 and so on. Drawn after walls and floors, it clears its own way."""
    x2, z2 = x1 + 3, z1 + 4
    for t in range(turns + 1):
        y = y0 + 7 * t
        d.box(x2, y, z1, x2, y, z2, step)
        d.box(x2, y + 1, z1, x2, y + 4, z2, "air")
        if t == turns:
            break
        path = [(x2 - 1, z1, 1, "west"), (x2 - 2, z1, 2, "west"), (x1, z1, 2, None), (x1, z1 + 1, 3, "south"), (x1, z1 + 2, 4, "south"), (x1, z1 + 3, 5, "south"),
                (x1, z2, 5, None), (x1 + 1, z2, 6, "east"), (x1 + 2, z2, 7, "east")]
        for x, z, up, facing in path:
            d.box(x, y + up + 1, z, x, y + up + 4, z, "air")
        for x, z, up, facing in path:
            d.set(x, y + up, z, stairs(step, facing) if facing else step)
            if up > 1 and facing:
                d.set(x, y + up - 1, z, stairs(step, opposite(facing), top=True))
        if core:
            d.box(x1 + 1, y + 1, z1 + 1, x2 - 1, y + 7, z2 - 1, core)


def stool(d, x, y, z, top="wood"):
    """A seat for long legs."""
    d.set(x, y, z, "wood_fence")
    d.set(x, y + 1, z, slab(top))


def high_table(d, x1, y, z1, x2, z2, top="wood"):
    """Two blocks high, on thin legs."""
    d.box(x1, y + 1, z1, x2, y + 1, z2, slab(top, top=True))
    for x in {x1, x2}:
        for z in {z1, z2}:
            d.set(x, y, z, "wood_fence")
            d.set(x, y + 1, z, top)


def chorus(d, x, y, z, arms=(), tall=3):
    """A chorus plant from its earth on layer y: a stem, arms as (side, height), and flowers on every end."""
    d.set(x, y, z, "end_stone")
    at = {height: side for side, height in arms}
    for up in range(1, tall + 1):
        sides = {"down": "true", "up": "true"}
        if up in at:
            sides[at[up]] = "true"
        d.set(x, y + up, z, "chorus_plant[" + ",".join(f"{k}={v}" for k, v in sides.items()) + "]")
    d.set(x, y + tall + 1, z, "chorus_flower[age=5]")
    for side, up in arms:
        a, b = step(x, z, side)
        d.set(a, y + up, b, f"chorus_plant[{opposite(side)}=true,up=true]")
        d.set(a, y + up + 1, b, "chorus_flower[age=5]")


# ---- The great chain

def link(d, x, y, z, plane, material=LINK, tall=5, only_free=False):
    """One link, standing up: three wide, its middle on x and z, its lowest layer on y. `plane` x or z is the way it is wide."""
    put = (lambda *a: free(d, *a)) if only_free else d.set
    for w in (-1, 0, 1):
        for up in range(tall):
            if w == 0 and 0 < up < tall - 1:
                continue
            px, pz = (x + w, z) if plane == "x" else (x, z + w)
            block = material
            if w and up in (0, tall - 1):
                block = stairs(material, {("x", 1): "west", ("x", -1): "east", ("z", 1): "north", ("z", -1): "south"}[plane, w], top=up == 0)
            put(px, y + up, pz, block)


def chain(d, x, z, top, bottom, start="x", material=LINK):
    """Links from layer `top` down, for as long as whole ones fit above `bottom`. Returns the lowest layer."""
    y, plane = top - 4, start
    while y >= bottom:
        link(d, x, y, z, plane, material)
        y -= 3
        plane = "z" if plane == "x" else "x"
    return y + 3


def round_x(d, x1, x2, cy, cz, inner, outer, block):
    """Part of a wheel whose axle lies along x."""
    for y in range(math.floor(cy - outer), math.ceil(cy + outer) + 1):
        for z in range(math.floor(cz - outer), math.ceil(cz + outer) + 1):
            if inner < math.hypot(y - cy, z - cz) <= outer:
                d.box(x1, y, z, x2, y, z, block)
