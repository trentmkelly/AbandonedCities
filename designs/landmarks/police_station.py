"""A fortress of a police station: battered plinth, corner turrets, a cell block with a caged exercise yard on its roof.

Main block on layers 2, 7 and 12, flat roof on 17. West wing: cells at street level, exercise cage above. East wing:
garage, with the shooting range above. A stair tower in the yard carries the radio mast.
There is a trail to follow: the red string on the detectives' board leads out of the room, up the stairs, and stops
in front of a banner in the commissioner's office.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log, split, join

d = Design("police_station", "Police station")
S = d.size
F0, F1, F2, RF = 2, 7, 12, 17
SIDE = {"north": "south", "south": "north", "east": "west", "west": "east"}


# ---------------------------------------------------------------- helpers

def trap(kind, facing, half="bottom", open=False):
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


class Face:
    """Draws on a façade as if it looked south: a runs along it, `out` points away from the building."""
    MAPS = {"south": {}, "north": {"north": "south", "south": "north"},
            "west": {"south": "west", "north": "east", "east": "south", "west": "north"},
            "east": {"south": "east", "north": "west", "east": "south", "west": "north"}}

    def __init__(self, side, base):
        self.side, self.base, self.map = side, base, self.MAPS[side]

    def at(self, a, out):
        return {"south": (a, self.base + out), "north": (a, self.base - out),
                "west": (self.base - out, a), "east": (self.base + out, a)}[self.side]

    def set(self, a, y, out, block):
        x, z = self.at(a, out)
        if not 0 <= x < S or not 0 <= z < S:
            return
        name, state = split(block)
        state = {self.map.get(k, k): self.map.get(v, v) for k, v in state.items()}
        d.set(x, y, z, join(name, state))

    def box(self, a1, y1, a2, y2, out, block):
        for a in range(a1, a2 + 1):
            for y in range(y1, y2 + 1):
                self.set(a, y, out, block)

    def window(self, a1, y1, a2, y2, glass="glass_pane", sill=True, arch=False):
        self.box(a1, y1, a2, y2, 0, glass)
        if sill:
            self.box(a1, y1 - 1, a2, y1 - 1, 1, stairs("trim", "north", top=True))
        if arch:
            self.set(a1, y2, 0, stairs("trim", "west", top=True))
            self.set(a2, y2, 0, stairs("trim", "east", top=True))
        self.box(a1, y2 + 1, a2, y2 + 1, 0, "trim")

    def barred(self, a1, y1, a2, y2):
        """Glass behind a cage of bars that stands forward of the wall."""
        self.box(a1, y1, a2, y2, 0, "glass_pane")
        self.box(a1, y1, a2, y2, 1, "iron_bars")
        self.box(a1, y1 - 1, a2, y1 - 1, 1, stairs("trim", "north", top=True))
        self.box(a1, y2 + 1, a2, y2 + 1, 1, slab("trim"))
        self.box(a1, y2 + 1, a2, y2 + 1, 0, "trim")


def chair(x, y, z, back, material="wood"):
    d.set(x, y, z, stairs(material, back))


def partition(x1, y, z1, x2, z2, height=4, post=4, panel="calcite"):
    n = 0
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for up in range(height):
                d.set(x, y + up, z, log("wood_beam") if n % post == 0 or (x, z) == (x2, z2) else "wood" if up == 0 else panel)
            n += 1


def opening(x, y, z, facing=None, high=2, open=False):
    d.clear(x, y, z, x, y + high - 1, z)
    if facing:
        d.door(x, y, z, facing, open=open)


def cell_door(x, y, z, facing, open=True):
    for up, half in ((0, "lower"), (1, "upper")):
        d.set(x, y + up, z, f"iron_door[facing={facing},half={half},hinge=left,open={str(open).lower()}]")


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, S - 1, 0, S - 1, "paving")
d.box(0, 0, 0, 1, 0, 25, "grass")
d.box(30, 0, 0, 31, 0, 25, "grass")
d.box(11, 0, 0, 21, 0, 13, "cobbles")
d.box(13, 0, 0, 17, 0, 4, "road")
d.box(23, 0, 0, 28, 0, 1, "road")
d.box(1, 0, 27, 9, 0, 31, "road")
d.box(9, 0, 27, 9, 0, 31, "white_concrete")
d.box(22, 0, 28, 30, 0, 30, "grass")
d.box(3, 0, 2, 9, 0, 13, "polished_andesite")
d.box(23, 0, 2, 28, 0, 13, "light_gray_concrete")

# ---------------------------------------------------------------- main block

X1, Z1, X2, Z2 = 2, 14, 29, 25
d.box(X1, 1, Z1, X2, 1, Z2, "foundation")
d.box(X1, F0, Z1, X2, F0, Z2, "floor")
d.walls(X1, F0, Z1, X2, F0, Z2, "foundation")
d.walls(X1, F0 + 1, Z1, X2, RF, Z2, "wall")
d.box(X1 + 1, F1, Z1 + 1, X2 - 1, F1, Z2 - 1, "floor")
d.box(X1 + 1, F2, Z1 + 1, X2 - 1, F2, Z2 - 1, "floor")
d.box(X1, RF, Z1, X2, RF, Z2, "flat_roof")
for x in (10, 21):                                         # the two walls that run right through, front to back
    d.box(x, F0 + 1, Z1 + 1, x, RF - 1, Z2 - 1, "wall")

south, north, west, east = Face("south", Z2), Face("north", Z1), Face("west", X1), Face("east", X2)


def dress(face, a1, a2, piers, plinth=True, low=1):
    """Plinth, bands, cornice, corbels and battlements along one side."""
    for a in range(a1, a2 + 1):
        if plinth:
            face.set(a, 1, 1, "foundation")
            face.set(a, 2, 1, stairs("trim", "north"))
        face.set(a, F2, 0, "trim")
        face.set(a, F1, 0, "trim")
        face.set(a, RF, 0, "trim")
        face.set(a, RF, 1, "trim")
        face.set(a, RF - 1, 1, stairs("trim", "north", top=True))
        face.set(a, RF + 1, 1, "wall")
        face.set(a, RF + 1, 0, slab("trim"))
        if (a - a1) % 4 in (0, 1):
            face.set(a, RF + 2, 1, "trim" if (a - a1) % 4 > 5 else "wall")
            face.set(a, RF + 3, 1, slab("trim"))
        else:
            face.set(a, RF + 2, 1, slab("trim"))
    for a in piers:
        face.box(a, low, a, RF - 1, 1, "accent")
        face.set(a, 1, 1, "foundation"), face.set(a, 2, 1, "foundation")
        face.set(a, F1, 1, "trim"), face.set(a, F2, 1, "trim")


dress(south, 5, 26, (9, 10, 21, 22))
dress(west, 14, 25, (14, 18, 23))
dress(east, 14, 25, (14, 18, 23))
dress(north, 2, 29, (2, 11, 12, 16, 22, 29), plinth=False, low=8)
for x in (11, 12, 16, 22):
    d.clear(x, 1, 13, x, RF - 2, 13)
for x in (12, 16):
    d.box(x, F0, 13, x, RF - 1, 13, "accent")

for sign in (0, 1):                                        # front windows, west half and its mirror image
    m = (lambda a: a) if not sign else (lambda a: 31 - a)
    span = lambda a, b: (min(m(a), m(b)), max(m(a), m(b)))
    for a, b in ((4, 5), (7, 8)):
        lo, hi = span(a, b)
        south.barred(lo, 4, hi, 5)
    lo, hi = span(6, 8)
    south.window(lo, F1 + 2, hi, F1 + 4, arch=True)
    south.window(lo, F2 + 2, hi, F2 + 3)
    lo, hi = span(11, 13)
    south.window(lo, F2 + 2, hi, F2 + 3)
for a, b in ((15, 17), (20, 21)):
    for face in (west, east):
        face.barred(a, 4, b, 5)
        face.window(a, F1 + 2, b, F1 + 3)
        face.window(a, F2 + 2, b, F2 + 3)
south.window(15, F2 + 2, 16, F2 + 3)
# back windows, over the wings and the yard
for a, b in ((4, 5), (7, 8), (13, 15), (24, 26)):
    north.window(a, F2 + 2, b, F2 + 3)
north.window(13, F1 + 2, 15, F1 + 4, arch=True)

# ---------------------------------------------------------------- corner turrets

def turret(cx, cz):
    def disc(y, radius, block, hollow=False):
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                far = math.hypot(x - cx, z - cz)
                if far > radius or not 0 <= x < S:
                    continue
                indoors = X1 < x < X2 and Z1 < z < Z2
                if hollow and (abs(x - cx) <= 1 and abs(z - cz) <= 1 or indoors):
                    if indoors or abs(x - cx) <= 1 and abs(z - cz) <= 1:
                        d.blocks.pop((x, y, z), None)
                    continue
                d.set(x, y, z, block)
    disc(5, 0.5, "trim"), disc(6, 1.1, "trim")
    disc(5, 1.1, "trim"), disc(4, 0.5, "trim")
    disc(6, 1.5, "trim")
    disc(F1, 2.3, "trim")
    for y in range(F1 + 1, RF + 1):
        disc(y, 2.3, "wall" if y not in (F2, RF) else "trim", hollow=True)
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            d.set(x, F1, z, "floor"), d.set(x, F2, z, "floor"), d.set(x, RF, z, "flat_roof")
    for x in range(max(cx - 3, X1 + 1), min(cx + 4, X2)):
        for z in range(cz - 3, Z2):
            d.set(x, F1, z, "floor"), d.set(x, F2, z, "floor"), d.set(x, RF, z, "flat_roof")
    out = -1 if cx < 16 else 1
    for y in (F1 + 2, F1 + 3, F1 + 4, F2 + 2, F2 + 3):
        d.set(cx + 2 * out, y, cz, "glass_pane"), d.set(cx, y, cz + 2, "glass_pane")
    for y in (F1 + 1, F2 + 1):
        d.set(cx + 2 * out, y, cz, "trim"), d.set(cx, y, cz + 2, "trim")
    # the cap: a ring of battlements was too much of a castle, so a pointed roof
    disc(RF + 1, 2.3, "trim")
    for y, radius in ((RF + 2, 2.3), (RF + 3, 1.5), (RF + 4, 1.5), (RF + 5, 1.1), (RF + 6, 1.1), (RF + 7, 0.5)):
        disc(y, radius, "roof")
    for side, (dx, dz) in {"north": (0, 2), "south": (0, -2), "west": (2, 0), "east": (-2, 0)}.items():
        for w in (-1, 0, 1):
            x, z = cx + dx + (w if dx == 0 else 0), cz + dz + (w if dz == 0 else 0)
            d.set(x, RF + 2, z, stairs("roof", side))
    for dx, dz, side in ((0, 1, "north"), (0, -1, "south"), (1, 0, "west"), (-1, 0, "east")):
        d.set(cx + dx, RF + 6, cz + dz, stairs("roof", side))
    for dx in (-1, 1):
        for dz in (-1, 1):
            d.set(cx + dx, RF + 4, cz + dz, stairs("roof", "south" if dz < 0 else "north"))
    d.set(cx, RF + 8, cz, "trim_wall")
    d.set(cx, RF + 9, cz, "lightning_rod[facing=up,powered=false]")


turret(2, 25)
turret(29, 25)

# ---------------------------------------------------------------- the entrance: a deep stone arch, steps, blue lamps

d.box(11, 1, 26, 20, F0, 28, "foundation")
d.box(11, F0 + 1, 26, 20, F1, 28, "accent")
d.clear(14, F0 + 1, 26, 17, F1 - 1, 28)
d.clear(12, F0 + 1, 26, 19, F1 - 2, 27)
d.box(12, F0, 26, 19, F0, 27, "paving")
d.box(14, F0, 28, 17, F0, 28, "paving")
for y in range(F0 + 1, F1):                                # rusticated front, every other course cut back
    if y % 2 == 0:
        d.box(11, y, 28, 13, y, 28, "trim"), d.box(18, y, 28, 20, y, 28, "trim")
for z in (26, 27, 28):
    d.set(14, F1 - 1, z, stairs("trim", "west", top=True)), d.set(17, F1 - 1, z, stairs("trim", "east", top=True))
d.box(11, F1, 26, 20, F1, 28, "trim")
for x in range(11, 21):                                    # the checkered band everybody knows
    for y in (F1, F1 + 1):
        d.set(x, y, 28, "blue_concrete" if (x + y) % 2 else "white_concrete")
d.box(11, F1 + 2, 28, 20, F1 + 2, 28, slab("trim"))
d.box(11, F1 + 1, 26, 11, F1 + 1, 27, "trim_wall"), d.box(20, F1 + 1, 26, 20, F1 + 1, 27, "trim_wall")
d.box(12, F1 + 1, 26, 19, F1 + 1, 27, "wood_leaves[persistent=true]")
for z, y in ((30, 1), (29, 2)):
    for x in range(13, 19):
        d.set(x, y, z, stairs("trim", "north"))
        for low in range(1, y):
            d.set(x, low, z, "foundation")
for x in (12, 19):
    d.box(x, 1, 29, x, 2, 30, "foundation")
    d.box(x, 3, 29, x, 3, 30, slab("trim"))
    d.box(x, 3, 30, x, 4, 30, "trim_wall")
    d.set(x, 5, 30, "lapis_block")
    d.set(x, 6, 30, slab("trim"))
# doors, and the great window over them
d.box(14, F0 + 1, 25, 17, F0 + 3, 25, "trim")
d.door(15, F0 + 1, 25, "north", hinge="left"), d.door(16, F0 + 1, 25, "north", hinge="right")
d.box(15, F0 + 3, 25, 16, F0 + 3, 25, "glass_pane")
for x in (12, 13, 18, 19):
    if x in (12, 19):
        d.box(x, 4, 25, x, 5, 25, "glass_pane")
south.box(13, F1 + 2, 18, F1 + 4, 0, "glass_pane")
for a in (13, 18):
    south.box(a, F1 + 1, a, F1 + 4, 1, "trim")
    south.box(a, F1 + 1, a, F1 + 4, 0, "trim")
south.set(14, F1 + 4, 0, stairs("trim", "west", top=True)), south.set(17, F1 + 4, 0, stairs("trim", "east", top=True))
south.box(13, F2, 18, F2, 1, "trim")

# ---------------------------------------------------------------- the crest on the roof, with the shield

A1, A2, AZ = 10, 21, 21
d.walls(A1, RF + 1, AZ, A2, RF + 5, Z2, "wall")
d.clear(A1 + 1, RF + 1, AZ + 1, A2 - 1, RF + 4, Z2 - 1)
d.box(A1, RF + 5, AZ, A2, RF + 5, Z2, "trim")
d.box(A1 + 1, RF + 6, AZ + 1, A2 - 1, RF + 6, Z2 - 1, slab("roof"))
d.clear(A1, RF + 1, 26, A2, RF + 3, 26)
for x in (A1, A1 + 1, A2 - 1, A2):
    d.box(x, RF + 1, 26, x, RF + 4, 26, "accent")
    d.set(x, RF + 5, 26, "trim")
d.box(12, RF + 6, 25, 19, RF + 8, 25, "wall")
d.box(12, RF + 9, 25, 19, RF + 9, 25, "trim")
d.box(12, RF + 9, 26, 19, RF + 9, 26, slab("trim"))
d.box(14, RF + 10, 25, 17, RF + 10, 25, slab("trim"))
for x, side in ((11, "east"), (20, "west")):
    d.set(x, RF + 6, 25, "trim"), d.set(x, RF + 7, 25, stairs("trim", side))
SHIELD = ["BBBBBBBB", "BBByyBBB", "ByyyyyyB", "BByyyyBB", "BByBByBB", " BBBBBB ", "  BBBB  ", "   BB   "]
for row, line in enumerate(SHIELD):
    for i, c in enumerate(line):
        if c != " ":
            d.set(12 + i, RF + 8 - row, 26, "blue_concrete" if c == "B" else "yellow_concrete")
d.box(A1 + 2, RF + 2, AZ, A1 + 3, RF + 2, AZ, "iron_bars"), d.box(A2 - 3, RF + 2, AZ, A2 - 2, RF + 2, AZ, "iron_bars")

# ---------------------------------------------------------------- west wing: cells, and the exercise cage on top

d.walls(2, 1, 1, 10, F1, 13, "wall")
d.clear(3, 1, 13, 9, F1, 13)
d.walls(2, 1, 1, 10, 1, 13, "foundation")
d.clear(3, 1, 13, 9, 1, 13)
d.box(2, F1, 1, 10, F1, 13, "paving")
wing_w, wing_n = Face("west", 2), Face("north", 1)
for a in range(1, 14):
    wing_w.set(a, F1, 1, stairs("trim", "north", top=True))
for a in range(2, 11):
    wing_n.set(a, F1, 1, stairs("trim", "north", top=True))
for a in (1, 5, 9):
    wing_w.box(a, 1, a, F1 - 1, 1, "accent"), wing_w.set(a, 1, 1, "foundation"), wing_w.set(a, F1, 1, "trim")
for a in (2, 6, 10):
    wing_n.box(a, 1, a, F1 - 1, 1, "accent"), wing_n.set(a, 1, 1, "foundation"), wing_n.set(a, F1, 1, "trim")
for a in (3, 7, 11):
    wing_w.box(a, 4, a, 5, 0, "iron_bars")
    wing_w.set(a, 3, 1, stairs("trim", "north", top=True)), wing_w.set(a, 6, 0, "trim")
for a in (4, 8):
    wing_n.box(a, 4, a, 5, 0, "iron_bars")
    wing_n.set(a, 3, 1, stairs("trim", "north", top=True)), wing_n.set(a, 6, 0, "trim")
# cage
for x in range(2, 11):
    for z in range(1, 14):
        if x in (2, 10) or z == 1:
            corner = z in (1, 5, 9, 13) if x in (2, 10) else x in (2, 6, 10)
            d.set(x, F1 + 1, z, "trim")
            for y in range(F1 + 2, F1 + 5):
                d.set(x, y, z, "trim_wall" if corner else "iron_bars")
            d.set(x, F1 + 5, z, slab("trim"))
        elif x == 6 or z in (5, 9):
            d.set(x, F1 + 5, z, "iron_bars")

# ---------------------------------------------------------------- east wing: garage below, shooting range above

d.walls(22, 1, 1, 29, F2, 13, "wall")
d.clear(23, 1, 13, 28, F2, 13)
d.walls(22, 1, 1, 29, 1, 13, "foundation")
d.clear(23, 1, 13, 28, 1, 13)
d.box(22, F1, 1, 29, F1, 13, "floor")
d.walls(22, F1, 1, 29, F1, 13, "trim"), d.box(23, F1, 13, 28, F1, 13, "floor")
d.box(22, F2, 1, 29, F2, 13, "flat_roof")
range_e, range_n, range_w = Face("east", 29), Face("north", 1), Face("west", 22)
for face, a1, a2, piers in ((range_e, 1, 13, (1, 5, 9)), (range_n, 22, 29, (22, 29))):
    face.box(a1, F2, a2, F2, 1, "trim")
    face.box(a1, F2 - 1, a2, F2 - 1, 1, stairs("trim", "north", top=True))
    face.box(a1, F1, a2, F1, 1, "trim")
    face.box(a1, F2 + 1, a2, F2 + 1, 1, "wall")
    face.box(a1, F2 + 2, a2, F2 + 2, 1, slab("trim"))
    for a in piers:
        face.box(a, 1, a, F2 - 1, 1, "accent"), face.set(a, 1, 1, "foundation"), face.set(a, F1, 1, "trim")
d.box(30, F2, 0, 30, F2 + 1, 0, "trim"), d.box(30, 1, 0, 30, F2 - 1, 0, "accent"), d.set(30, F2 + 2, 0, slab("trim"))
d.box(22, F2 + 1, 1, 22, F2 + 1, 13, "wall"), d.box(22, F2 + 2, 1, 22, F2 + 2, 13, slab("trim"))
for a, b in ((2, 4), (6, 8), (10, 12)):
    range_e.barred(a, 3, b, 4)
    range_e.window(a, F1 + 3, b, F1 + 3)
d.clear(24, 1, 1, 27, 4, 1)                                # garage door, rolled up
d.box(24, 5, 1, 27, 5, 1, "blue_concrete")
range_n.box(23, 5, 23, 5, 1, "trim"), range_n.box(28, 5, 28, 5, 1, "trim")
range_n.box(23, 6, 28, 6, 1, slab("trim"))
range_n.box(23, 1, 23, 5, 1, "trim"), range_n.box(28, 1, 28, 5, 1, "trim")
range_n.window(24, F1 + 3, 27, F1 + 3)
range_w.box(3, F1 + 3, 5, F1 + 3, 0, "glass_pane")

# ---------------------------------------------------------------- stair tower and radio mast

TX1, TZ1, TX2, TZ2 = 17, 8, 21, 14
TT = 22                                                    # its top
d.clear(18, 1, 9, 20, TT, 13)
d.walls(TX1, 1, TZ1, TX2, TT, TZ2, lambda x, y, z: None if z == TZ2 and y <= RF else "wall")
d.walls(TX1, 1, TZ1, TX2, 2, TZ2 - 1, "foundation")
for x in (TX1, TX2):
    d.box(x, 3, TZ1, x, TT, TZ1, "accent")
for y in (F1, F2, RF):
    d.box(TX1, y, TZ1, TX2, y, TZ1, "trim"), d.box(TX1, y, TZ1, TX1, y, TZ2 - 1, "trim"), d.box(TX2, y, TZ1, TX2, y, TZ2 - 1, "trim")
d.box(18, 1, 9, 20, 1, 13, "foundation")
d.box(18, F0, 9, 20, F0, 13, "floor")
for base in (F0, F1, F2):
    d.set(19, base + 5, 13, slab("wood", top=True)), d.set(18, base + 5, 13, slab("wood", top=True))
    for i, z in enumerate((12, 11, 10)):
        d.set(18, base + 1 + i, z, stairs("wood", "north"))
        if i:
            d.set(18, base + i, z, stairs("wood", "south", top=True))
    d.box(18, base + 3, 9, 20, base + 3, 9, slab("wood", top=True))
    for i, z in enumerate((10, 11)):
        d.set(20, base + 4 + i, z, stairs("wood", "south"))
        d.set(20, base + 3 + i, z, stairs("wood", "north", top=True))
    d.box(20, base + 5, 12, 20, base + 5, 13, slab("wood", top=True))
d.box(19, F0 + 1, 10, 19, RF + 1, 12, "iron_bars")
d.box(18, RF + 1, 12, 18, RF + 1, 12, "iron_bars")
tower_n = Face("north", TZ1)
for y in (5, 6, 10, 11, 15, 16, 20):
    tower_n.set(19, y, 0, "glass_pane")
for y in (4, 9, 14):
    tower_n.set(19, y, 1, stairs("trim", "north", top=True))
d.clear(19, RF + 1, 14, 19, RF + 2, 14)
d.door(19, RF + 1, 14, "north", open=True)
d.walls(TX1 - 1, TT + 1, TZ1 - 1, TX2 + 1, TT + 1, TZ2 + 1, "trim")
d.box(TX1, TT + 1, TZ1, TX2, TT + 1, TZ2, "flat_roof")
for x in range(TX1 - 1, TX2 + 2):
    d.set(x, TT, TZ1 - 1, stairs("trim", "south", top=True)), d.set(x, TT, TZ2 + 1, stairs("trim", "north", top=True))
for z in range(TZ1, TZ2 + 1):
    d.set(TX1 - 1, TT, z, stairs("trim", "east", top=True)), d.set(TX2 + 1, TT, z, stairs("trim", "west", top=True))
MX, MZ, M = 19, 11, TT + 2
for y in range(M, M + 10):
    for x in (MX - 1, MX, MX + 1):
        for z in (MZ - 1, MZ, MZ + 1):
            edge = (x != MX) + (z != MZ)
            if edge == 2 or edge == 1 and (y - M) % 3 == 2:
                d.set(x, y, z, "iron_bars")
d.box(MX, M + 9, MZ, MX, M + 9, MZ, "iron_block")
d.box(MX, M + 10, MZ, MX, M + 16, MZ, "iron_bars")
for y, reach in ((M + 11, 3), (M + 13, 2), (M + 15, 1)):
    d.box(MX - reach, y, MZ, MX + reach, y, MZ, "iron_bars")
d.set(MX, M + 17, MZ, "red_stained_glass")
d.set(MX, M + 18, MZ, "lightning_rod[facing=up,powered=false]")


for x, z, top in ((1, 0, F1 - 1), (1, 13, RF - 1), (30, 13, RF - 1)):       # corners where two piers meet
    d.box(x, 1, z, x, top, z, "accent"), d.set(x, 1, z, "foundation")
    d.set(x, F1, z, "trim")
d.set(1, F1, 0, "trim")
for x in (1, 30):
    d.set(x, F2, 13, "trim"), d.set(x, RF, 13, "trim"), d.set(x, RF + 1, 13, "wall"), d.set(x, RF + 2, 13, slab("trim"))

# ================================================================ inside
# ---------------------------------------------------------------- hall

G = F0 + 1
d.clear(11, F1, 18, 20, F1, 24)                            # the hall is two storeys high
for x in range(11, 21):
    for z in range(15, 25):
        d.set(x, F0, z, "polished_diorite" if (x + z) % 2 else "polished_andesite")
for x, z in ((15, 22), (16, 22), (15, 21), (16, 21), (14, 21), (17, 21), (14, 22), (17, 22), (15, 20), (16, 20), (15, 23), (16, 23)):
    d.set(x, F0, z, "blue_concrete" if x in (15, 16) and z in (21, 22) else "light_blue_terracotta")
# twin stairs up both sides, boxed in below
for x in (11, 19):
    d.flight(x, G, 22, "north", 5, width=2, material="trim", under=None)
for i in range(5):
    for x in (11, 12, 19, 20):
        d.box(x, G, 22 - i, x, G + i - 1, 22 - i, "wood") if i else None
    for x in (13, 18):
        d.set(x, G + i, 22 - i, "trim_wall"), d.set(x, G + i + 1, 22 - i, "trim_wall") if i < 4 else None
        for y in range(G, G + i):
            d.set(x, y, 22 - i, "wood")
for x in range(13, 19):
    d.set(x, F1 + 1, 18, "trim_wall")
    d.set(x, F1, 18, "trim")
for x in (13, 18):
    d.box(x, G, 18, x, F1 - 1, 18, "accent")
    d.set(x, F1 + 1, 18, "trim"), d.set(x, F1 + 2, 18, "potted_fern")
# the desk: raised, so that the sergeant looks down on everyone
for x in range(14, 18):
    d.set(x, F0 + 1, 17, slab("wood", top=False))
    d.set(x, G, 18, "wood"), d.set(x, G + 1, 18, "wood_slab[type=bottom]")
d.set(15, G + 1, 18, "wood_slab[type=double]")
d.set(15, G + 1, 18, "wood")
d.set(15, G + 2, 18, "bell[attachment=floor,facing=south]")
chair(16, G, 17, "north")
for x in (14, 15, 16, 17):                                 # panelled front, a brass rail, a lamp at each end
    d.set(x, G, 19, trap("wood", "south", open=True))
    d.set(x, G, 18, log("wood_beam", "x"))
for x in (14, 17):
    d.set(x, G + 1, 18, "wood_beam[axis=y]"), d.set(x, G + 2, 18, "blue_candle[candles=1,lit=false]")
d.set(16, G + 1, 18, "chiseled_bookshelf[facing=north]"), d.set(15, G + 1, 18, log("wood_beam", "x"))
d.box(12, G, 15, 12, G + 1, 15, "chiseled_bookshelf[facing=south]"), d.box(15, G, 15, 17, G, 15, "barrel[facing=south]")
d.set(15, G + 1, 15, "wood_slab[type=bottom]"), d.set(16, G + 1, 15, "note_block"), d.set(17, G + 1, 15, "potted_cactus")
for x in (16, 17, 18):
    d.set(x, G + 2, 15, "tripwire_hook[facing=south]") if x != 18 else None      # the keys
d.loot(17, G, 15, "office", "south")
# benches for those who wait, the notice board, a lost umbrella
for z in (23, 24):
    d.set(11, G, z, "wood_slab[type=bottom]")
d.set(12, G, 24, "wood_slab[type=bottom]"), d.set(13, G, 24, "potted_fern"), d.set(18, G, 24, "potted_fern")
for z in (23, 24):
    d.set(11, G + 2, z, ["birch_wall_sign[facing=east]", "pale_oak_wall_sign[facing=east]"][z - 23])
for x in (15, 16):                                         # the hall lamp
    d.set(x, F2 - 1, 20, "iron_chain[axis=y]"), d.set(x, F2 - 2, 20, "redstone_lamp")
# way out to the yard
d.clear(13, F0, 14, 14, G + 2, 14)
d.box(13, F0, 14, 14, F0, 14, "paving")
d.door(13, G, 14, "south", hinge="right"), d.door(14, G, 14, "south", hinge="left")
d.box(13, G + 2, 14, 14, G + 2, 14, "glass_pane")
d.flight(14, 1, 12, "south", 2, width=2, material="trim", under="foundation")
d.box(12, F0 + 4, 13, 15, F0 + 4, 13, slab("trim"))
d.clear(12, 1, 13, 12, F0 + 3, 13), d.box(12, F0 + 4, 13, 12, RF - 1, 13, "accent")
for x in (12, 15):
    d.box(x, 1, 13, x, F0, 13, "foundation"), d.set(x, G, 13, "trim_wall")
# tower doors on every floor
for y in (F0, F1, F2):
    opening(19, y + 1, 14, None, high=3)
    d.set(19, y + 3, 14, "trim")

# ---------------------------------------------------------------- west: booking hall and interview room

opening(10, G, 16, "west")
partition(3, G, 20, 9, 20)
d.set(4, G + 1, 20, "calcite")
for z in (17, 18):                                         # stand here, look at the birdie: the striped wall
    for i, y in enumerate(range(G, G + 4)):
        d.set(3, y, z, "white_concrete" if i % 2 else "light_gray_concrete")
d.set(5, G, 18, "wood_fence"), d.set(5, G + 1, 18, "observer[facing=west]")
d.set(5, G, 15, "wood"), d.set(6, G, 15, "wood_slab[type=top]"), d.set(7, G, 15, "cartography_table"), d.set(5, G + 1, 15, "black_carpet")
chair(6, G, 16, "south")
d.set(3, G, 15, "barrel[facing=up]"), d.set(3, G + 1, 15, "barrel[facing=east]")
d.set(9, G, 19, "wood_slab[type=bottom]"), d.set(9, G, 17, "wood_slab[type=bottom]"), d.set(9, G, 18, "wood_slab[type=bottom]")
d.set(6, F1 - 1, 17, "redstone_lamp")
# interview room, and the dark little room behind the glass
d.box(7, G, 21, 7, F1 - 1, 24, "wall")
d.box(7, G + 1, 22, 7, G + 1, 23, "tinted_glass"), d.box(7, G + 2, 22, 7, G + 2, 23, "tinted_glass")
d.box(3, F0, 21, 6, F0, 24, "light_gray_concrete"), d.box(8, F0, 21, 9, F0, 24, "black_concrete")
opening(6, G, 20, "south"), opening(8, G, 20, "south")
d.set(4, G, 22, "wood_fence"), d.set(4, G, 23, "wood_fence")
d.set(4, G + 1, 22, "gray_carpet"), d.set(4, G + 1, 23, "gray_carpet")
chair(3, G, 22, "west"), chair(5, G, 23, "east")
d.set(5, G, 21, None), chair(5, G, 24, "south")                 # knocked over against the wall
d.set(4, F1 - 1, 22, "iron_chain[axis=y]"), d.set(4, F1 - 2, 22, "redstone_lamp")
d.set(9, G, 22, "note_block"), d.set(9, G, 23, "wood_slab[type=top]"), d.set(9, G + 1, 23, "candle[candles=2,lit=false]")
chair(8, G, 24, "south")

# ---------------------------------------------------------------- cells

d.clear(8, F0, 14, 9, G + 2, 14)
d.box(8, F0, 14, 9, F0, 14, "polished_andesite")
d.set(8, G, 14, "iron_bars"), d.set(8, G + 1, 14, "iron_bars"), d.box(8, G + 2, 14, 9, G + 2, 14, "iron_bars")
cell_door(9, G, 14, "north")
d.flight(9, 1, 12, "south", 2, width=2, material="trim", under="foundation")
for z in (5, 9):
    d.box(3, 1, z, 6, F1 - 1, z, "wall")
d.box(7, 1, 2, 7, F1 - 1, 13, "iron_bars")
for z in (5, 9):
    d.box(7, 1, z, 7, F1 - 1, z, "accent")
d.box(7, 3, 2, 7, 3, 13, lambda x, y, z: None if z in (5, 9) else "iron_block")
d.box(7, F1 - 1, 2, 7, F1 - 1, 13, "iron_block")
cell_door(7, 1, 3, "west"), cell_door(7, 1, 7, "west", open=False), cell_door(7, 1, 10, "west")
# a tidy one
d.bed(4, 1, 2, "west", "gray"), d.set(3, 1, 4, "cauldron"), d.set(3, 2, 3, None), d.set(5, 1, 4, "wood_slab[type=bottom]")
# the locked one: the bed has been dragged away from the wall, and behind it...
d.bed(5, 1, 6, "west", "gray"), d.set(3, 1, 6, "cauldron")
d.dig(3, -2, 8, 3, 0, 8), d.dig(1, -2, 8, 2, -1, 8), d.dig(1, 0, 8, 1, 0, 8)
d.box(3, -2, 8, 3, 0, 8, "ladder[facing=west]")
d.box(1, -2, 8, 1, 0, 8, "ladder[facing=south]")
d.box(4, -2, 8, 4, -1, 8, "coarse_dirt"), d.box(1, -2, 7, 1, -1, 7, "coarse_dirt"), d.box(0, -2, 8, 0, 0, 8, "coarse_dirt")
d.box(1, -3, 8, 3, -3, 8, "coarse_dirt"), d.box(2, -2, 7, 3, -1, 7, "coarse_dirt"), d.box(1, -2, 9, 3, -1, 9, "coarse_dirt")
d.set(4, 1, 8, "coarse_dirt"), d.set(5, 1, 8, "brown_carpet")
d.set(2, 0, 8, "foundation")
d.loot(6, 1, 8, "tools", "north")
# the big one, for Saturday nights
d.box(3, 1, 11, 3, 1, 13, "wood_slab[type=bottom]"), d.box(4, 1, 13, 5, 1, 13, "wood_slab[type=bottom]")
d.set(6, 1, 13, "cauldron"), d.set(4, 1, 11, "gray_carpet")
d.set(3, 2, 10, "polished_blackstone_button[face=wall,facing=south]")
# the warder's corner, and the door to the yard
d.set(9, 1, 2, "wood_slab[type=top]"), chair(8, 1, 2, "west"), d.set(9, 2, 2, "candle[lit=false]")
d.set(9, 2, 5, "tripwire_hook[facing=west]"), d.set(9, 2, 6, "tripwire_hook[facing=west]")
opening(10, 1, 4, "west")
d.set(10, 3, 4, "trim")
for z in (3, 7, 11):
    d.set(8, F1 - 1, z, "redstone_lamp")

# ---------------------------------------------------------------- exercise yard on the roof of the cells

opening(6, F1 + 1, 14, None)
cell_door(6, F1 + 1, 14, "north")
d.box(4, F1, 3, 8, F1, 11, lambda x, y, z: "paving_2" if x in (4, 8) or z in (3, 11) else None)
d.box(6, F1 + 1, 2, 6, F1 + 3, 2, "wood_fence")
d.set(6, F1 + 4, 2, "white_concrete"), d.set(6, F1 + 3, 3, "hopper[facing=down]")
d.box(3, F1 + 1, 6, 3, F1 + 1, 8, "wood_slab[type=bottom]"), d.set(9, F1 + 1, 12, "barrel[facing=up]")
d.set(7, F1 + 1, 7, "polished_blackstone_button[face=floor,facing=north]")

# ---------------------------------------------------------------- east: muster room, canteen, way to the garage

opening(21, G, 23, "east"), opening(21, G, 16, "east")
partition(22, G, 18, 28, 18)
opening(25, G, 18, "south")
d.box(28, G + 1, 20, 28, G + 3, 23, "green_terracotta")     # the blackboard
d.set(27, G, 21, "lectern[facing=west]")
for z in (20, 22, 24):
    for x in (23, 24):
        chair(x if z != 22 else x, G, z, "west", "wood") if (x, z) != (24, 24) else None
d.set(26, G, 24, "barrel[facing=up]"), d.set(27, G, 24, "barrel[facing=up]"), d.set(27, G + 1, 24, "blue_carpet")
d.set(25, F1 - 1, 21, "redstone_lamp")
# canteen, the length of a cup of coffee
d.set(22, G, 17, "smooth_quartz"), d.set(23, G, 17, "smoker[facing=north]"), d.set(24, G, 17, "cauldron")
d.set(22, G + 1, 17, "brewing_stand"), d.loot(23, G, 15, "kitchen", "south"), d.set(24, G, 15, "wood_slab[type=top]")
d.set(24, G + 1, 15, "cake[bites=5]")
d.set(22, G, 15, "barrel[facing=south]")
d.box(28, G, 16, 28, G + 1, 17, "barrel[facing=west]")
d.clear(27, F0, 14, 27, G + 1, 14), d.set(27, F0, 14, "paving")
d.door(27, G, 14, "south", open=False)
d.flight(27, 1, 12, "south", 2, material="trim", under="foundation")

# ---------------------------------------------------------------- cars

def car(body="black_concrete", doors="white_concrete", light="blue_candle[candles=4,lit=false]"):
    """A patrol car, 3 wide and 6 long; its nose to the south. Returned as a part to paste."""
    c = Design("car", "Car", size=9, monument=True)
    for z in range(1, 7):
        c.box(1, 0, z, 3, 0, z, body)
    for z in (2, 5):
        for x, side in ((0, "west"), (4, "east")):
            c.set(1 if x == 0 else 3, 0, z, "gray_concrete")
            c.set(x, 0, z, f"stone_button[face=wall,facing={side}]")
    for z in (3, 4):
        c.set(1, 0, z, doors), c.set(3, 0, z, doors)
    c.box(1, 1, 2, 3, 1, 4, "gray_stained_glass")
    c.set(2, 1, 3, "air"), c.set(2, 1, 4, "gray_stained_glass")
    c.box(1, 2, 2, 3, 2, 4, "white_carpet" if doors == "white_concrete" else "blue_carpet")
    c.set(1, 2, 3, "blue_carpet"), c.set(3, 2, 3, "blue_carpet"), c.set(2, 2, 3, light)
    for x in (1, 3):
        c.set(x, 0, 7, "stone_button[face=wall,facing=south]")
        c.set(x, 0, 0, "crimson_button[face=wall,facing=north]")
    return {at: block for at, block in c.blocks.items() if block != "air"}


def park(x, z, turns, **look):
    d.paste(car(**look), x, 1, z, turns=turns)


# outside the front door, nose to the west; and one in the yard, about to leave
park(1, 27, 1)
park(13, 2, 2)

# ---------------------------------------------------------------- garage: a van with its back doors open

d.clear(27, G, 13, 27, G + 3, 13)
VAN = "blue_concrete"
d.box(24, 1, 3, 26, 3, 9, VAN)
d.clear(25, 2, 5, 25, 3, 9)
for z in (4, 8):
    for x, side in ((24, "west"), (26, "east")):
        d.set(x, 1, z, "gray_concrete")
        d.set(x - 1 if side == "west" else x + 1, 1, z, f"stone_button[face=wall,facing={side}]")
d.box(24, 2, 3, 26, 2, 3, "light_gray_stained_glass"), d.box(24, 3, 3, 26, 3, 3, VAN)
d.box(24, 1, 3, 26, 1, 3, "white_concrete")
for x in (24, 26):
    d.set(x, 2, 4, "light_gray_stained_glass")
    d.box(x, 2, 5, x, 2, 9, "white_concrete"), d.set(x, 3, 7, "iron_bars")
    d.set(x, 1, 2, "stone_button[face=wall,facing=north]")
d.box(24, 4, 3, 26, 4, 9, "blue_carpet"), d.set(25, 4, 4, "blue_candle[candles=4,lit=false]")
d.set(25, 1, 9, "gray_concrete")
d.set(28, 1, 3, "smithing_table"), d.set(28, 1, 4, "wood_slab[type=top]"), d.set(28, 1, 5, "wood_slab[type=top]"), d.set(28, 2, 5, "grindstone[face=floor,facing=west]")
d.loot(28, 1, 6, "tools", "west"), d.set(28, 1, 7, "anvil[facing=south]"), d.box(28, 1, 9, 28, 2, 9, "barrel[facing=west]")
d.set(23, 1, 12, "coal_block"), d.set(23, 1, 13, "coal_block"), d.set(24, 1, 13, "coal_block"), d.set(23, 2, 13, "black_carpet")
d.set(25, 0, 11, "gray_concrete"), d.set(25, 0, 12, "gray_concrete"), d.set(24, 0, 11, "gray_concrete")
opening(22, 1, 11, "east")
for z in (4, 10):
    d.set(25, F1 - 1, z, "redstone_lamp")

# ---------------------------------------------------------------- yard

d.box(11, 1, 1, 21, 3, 1, "wall")
d.box(11, 1, 1, 21, 1, 1, "foundation")
d.box(11, 4, 1, 21, 4, 1, slab("trim"))
for x in (12, 18):
    d.box(x, 1, 1, x, 4, 1, "accent"), d.set(x, 5, 1, "trim"), d.set(x, 6, 1, "redstone_lamp"), d.set(x, 7, 1, slab("trim"))
d.clear(13, 1, 1, 17, 4, 1)
d.box(13, 5, 1, 17, 5, 1, "iron_bars")
d.box(18, 1, 2, 18, 3, 4, "iron_bars")                     # the gate, slid aside
# kennel run in the corner of the yard, by the tower
for z in (3, 4, 5, 6):
    d.box(19, 1, z, 19, 2, z, "iron_bars") if z != 5 else None
d.box(20, 1, 6, 21, 2, 6, "iron_bars")
d.box(20, 3, 2, 21, 3, 3, slab("roof")), d.box(19, 3, 2, 19, 3, 3, slab("roof")), d.set(19, 1, 2, "wood"), d.set(19, 2, 2, "wood")
d.set(20, 1, 2, "hay_block"), d.set(21, 1, 2, "hay_block"), d.set(21, 1, 5, "cauldron")
d.set(20, 1, 5, "polished_blackstone_button[face=floor,facing=north]")
# pump, bins
d.set(11, 1, 9, "red_concrete"), d.set(11, 2, 9, "white_concrete"), d.set(11, 3, 9, slab("trim")), d.set(12, 2, 9, "lever[face=wall,facing=east]")
d.set(11, 1, 12, "barrel[facing=up]"), d.set(11, 1, 13, "barrel[facing=up]"), d.set(16, 1, 12, "composter")

# ---------------------------------------------------------------- first floor

U = F1 + 1
opening(10, U, 16, "west"), opening(21, U, 16, "east")
d.box(11, F1, 15, 20, F1, 17, "floor")
d.box(12, F1, 16, 19, F1, 16, "floor")
d.set(13, U, 15, "wood_slab[type=bottom]"), d.set(14, U, 15, "wood_slab[type=bottom]"), d.set(16, U, 15, "potted_fern")
d.set(16, F2 - 1, 16, "redstone_lamp")
for x in (13, 18):
    d.set(x, F2 - 1, 18, stairs("wood", "north", top=True))
# the detectives: three desks, a coat, and the board
def desk(x, z, side="north", extra="candle[candles=1,lit=false]"):
    d.set(x, U, z, "wood"), d.set(x + 1, U, z, "wood_slab[type=top]"), d.set(x + 1, U + 1, z, "white_carpet")
    d.set(x, U + 1, z, extra)
    chair(x + 1, U, z + (1 if side == "north" else -1), "south" if side == "north" else "north")
desk(4, 17, "north", "potted_cactus")
desk(4, 21, "north", "brown_candle[candles=3,lit=false]")
d.box(9, U, 19, 9, U, 23, "wood_slab[type=top]")
d.box(9, U + 1, 19, 9, U + 3, 23, "packed_mud")
for z, y, pin in ((19, 2, "birch_wall_sign"), (20, 3, "crimson_button"), (21, 2, "pale_oak_wall_sign"), (21, 1, "crimson_button"), (22, 3, "birch_wall_sign"),
                  (23, 2, "crimson_button"), (23, 1, "birch_wall_sign"), (20, 1, "pale_oak_wall_sign"), (19, 3, "crimson_button")):
    d.set(8, U + y, z, pin + ("[face=wall,facing=west]" if "button" in pin else "[facing=west]"))
d.set(9, U, 18, "barrel[facing=up]"), d.box(3, U, 18, 3, U + 1, 19, "barrel[facing=east]")
d.loot(3, U, 20, "office", "east"), d.box(3, U, 15, 4, U + 2, 15, "bookshelf")
d.set(2, U, 26, "wood_slab[type=bottom]"), d.set(1, U, 25, "wood_slab[type=bottom]")
d.set(6, F2 - 1, 19, "redstone_lamp")

# lockers and showers, then the armoury in its cage
partition(22, U, 19, 28, 19)
d.box(28, U, 15, 28, U + 1, 18, "barrel[facing=west]")
d.box(24, U, 17, 26, U, 17, "wood_slab[type=bottom]")
for x in (22, 23):
    d.set(x, U, 18, "cauldron"), d.set(x, U + 2, 18, "tripwire_hook[facing=north]")
    d.set(x, F1, 18, "polished_diorite"), d.set(x, F1, 17, "polished_diorite")
d.set(24, U, 18, "wood"), d.set(24, U + 1, 18, "wood")
d.set(26, U + 2, 18, "blue_wall_banner[facing=north]"), d.set(27, U + 2, 18, "blue_wall_banner[facing=north]")
d.set(26, U, 18, "polished_blackstone_button[face=floor,facing=north]")
opening(25, U, 19), cell_door(25, U, 19, "south")
d.box(22, F1, 20, 28, F1, 24, "light_gray_concrete")
d.box(22, U, 22, 24, U, 22, "wood"), d.box(22, U + 1, 22, 24, U + 3, 22, "iron_bars"), d.box(26, U, 22, 28, U + 3, 22, "iron_bars")
d.set(25, U + 2, 22, "iron_bars"), d.set(25, U + 3, 22, "iron_bars")
d.set(23, U + 1, 22, None), d.clear(23, U + 1, 22, 23, U + 1, 22)
d.box(22, U, 24, 23, U + 1, 24, "barrel[facing=north]"), d.loot(24, U, 24, "armory", "north"), d.loot(22, U, 23, "armory", "east")
d.set(27, U, 24, "smithing_table"), d.set(28, U, 23, "target"), d.set(28, U, 21, "fletching_table"), d.set(22, U, 20, "wood_slab[type=top]")
d.set(29, U, 26, "barrel[facing=north]")
d.set(25, F2 - 1, 21, "redstone_lamp")

# ---------------------------------------------------------------- shooting range

d.clear(25, U, 14, 25, U + 1, 14)
d.door(25, U, 14, "north", open=True)
d.box(23, F1, 2, 28, F1, 9, "gray_concrete")
for x in (23, 25, 27):
    d.box(x, U, 2, x + 1, U + 3, 2, "hay_block")
    d.set(x, U + 1, 3, "target"), d.set(x, U, 3, "wood_fence")
for x in (24, 26, 28):                                     # booths
    d.box(x, U, 10, x, U + 1, 11, "wood")
for x in (23, 25, 27):
    d.set(x, U, 10, "wood_slab[type=top]")
d.clear(28, U, 11, 28, U + 1, 11), d.set(28, U, 10, "wood")
d.clear(28, U + 1, 10, 28, U + 1, 10)
d.set(28, U, 10, "wood_fence_gate[facing=north,open=true]")
d.set(25, U + 1, 10, "stone_button[face=floor,facing=north]"), d.set(23, U, 13, "barrel[facing=up]")
d.set(27, U, 13, "wood_slab[type=bottom]"), d.set(28, U, 13, "wood_slab[type=bottom]")
for z in (4, 8, 12):
    d.set(25, F2 - 1, z, "redstone_lamp")

# ---------------------------------------------------------------- second floor

T = F2 + 1
opening(10, T, 15, "west"), opening(21, T, 16, "east")
partition(11, T, 18, 20, 18, height=4, post=3)
d.clear(15, T, 18, 16, T + 1, 18), d.door(15, T, 18, "south", hinge="right"), d.door(16, T, 18, "south", hinge="left", open=True)
d.box(11, F2, 15, 20, F2, 17, "floor")
d.box(12, F2, 16, 20, F2, 16, "blue_wool")
d.set(11, T, 17, "potted_fern"), d.set(13, T, 17, "wood_slab[type=bottom]"), d.set(14, T, 17, "wood_slab[type=bottom]")
d.set(18, T, 17, "wood_slab[type=bottom]"), d.set(16, RF - 1, 16, "redstone_lamp")
# the commissioner
d.box(14, F2, 20, 17, F2, 23, "blue_wool"), d.box(15, F2, 21, 16, F2, 22, "yellow_wool")
d.box(14, T, 22, 17, T, 22, "wood_slab[type=top]"), d.set(14, T, 22, "wood"), d.set(17, T, 22, "wood")
d.set(17, T + 1, 22, "lectern[facing=north]"), d.set(17, T + 1, 22, "candle[candles=2,lit=false]"), d.set(14, T + 1, 22, "bell[attachment=floor,facing=north]")
chair(15, T, 23, "south", "mangrove"), chair(15, T, 20, "north"), chair(16, T, 20, "north")
for x in (13, 18):
    d.set(x, T, 24, "blue_banner[rotation=8]")
d.box(20, T, 20, 20, T + 2, 22, "bookshelf"), d.set(20, T + 1, 21, "wood_slab[type=bottom]"), d.set(20, T + 2, 21, None)
d.loot(20, T, 23, "office", "west"), d.set(20, T, 24, "jukebox"), d.set(20, T, 19, "potted_dead_bush")
d.set(16, RF - 1, 21, "redstone_lamp")
# his bookcase, and what stands behind it
d.box(12, T, 22, 12, RF - 1, 24, "bookshelf"), d.box(11, T + 2, 21, 12, RF - 1, 21, "wood")
d.set(12, T, 21, "bookshelf"), d.set(12, T + 1, 21, "bookshelf")
d.set(11, T, 21, "blue_banner[rotation=8]")
d.box(11, T, 24, 11, RF, 24, "ladder[facing=north]")
d.set(11, T, 23, "red_carpet")
d.box(11, F2, 19, 11, F2, 24, "floor")

# the den in the crest: cards, bottles, and everything that never reached the evidence room
L = RF + 1
d.box(12, RF, 22, 20, RF, 24, "floor")
d.box(14, L, 22, 16, L, 24, "red_carpet")
d.set(15, L, 23, "wood_fence"), d.set(15, L + 1, 23, "green_carpet")
chair(14, L, 23, "west"), chair(16, L, 23, "east"), chair(15, L, 22, "north")
d.set(20, L, 22, "barrel[facing=up]"), d.set(20, L + 1, 22, "brewing_stand"), d.set(20, L, 23, "barrel[facing=west]")
d.loot(20, L, 24, "treasure", "west"), d.set(19, L, 24, "jukebox"), d.set(18, L, 24, "barrel[facing=up]"), d.set(18, L + 1, 24, "candle[candles=3,lit=false]")
d.set(12, L, 24, None), d.set(18, L, 22, "wood_slab[type=bottom]"), d.set(17, L, 22, "wood_slab[type=bottom]")
d.set(15, L + 3, 23, "redstone_lamp")

# evidence room: racks of labelled oddities behind a counter
d.box(3, T, 18, 7, T, 18, "wood"), d.box(3, T + 1, 18, 7, T + 3, 18, "iron_bars"), d.clear(5, T + 1, 18, 5, T + 1, 18)
d.box(9, T, 18, 9, T + 3, 18, "iron_bars"), d.box(8, T + 2, 18, 8, T + 3, 18, "iron_bars"), cell_door(8, T, 18, "south")
ODD = ["skeleton_skull[rotation=6]", "potted_poppy", "potted_blue_orchid", "cake", "stone_button[face=floor,facing=north]", "bell[attachment=floor,facing=north]",
       "red_candle[candles=2,lit=false]", "lantern", "brewing_stand", "potted_wither_rose", "amethyst_cluster[facing=up]", "flower_pot"]
n = 0
for z in (20, 22):
    for x in range(4, 7):
        d.set(x, T, z, "barrel[facing=north]" if (x + z) % 3 else "chiseled_bookshelf[facing=north]")
        d.set(x, T + 1, z, "wood_slab[type=bottom]" if (x + z) % 2 else "barrel[facing=south]")
        if (x + z) % 2 == 0:
            d.set(x, T + 2, z, ODD[n % len(ODD)] if "lantern" not in ODD[n % len(ODD)] else "flower_pot")
            n += 1
d.loot(3, T, 21, "warehouse", "east"), d.set(3, T, 20, "barrel[facing=up]"), d.set(3, T + 1, 20, "skeleton_skull[rotation=4]")
d.box(5, T, 24, 7, T, 24, "barrel[facing=north]"), d.set(6, T + 1, 24, "potted_crimson_fungus"), d.set(7, T + 1, 24, "stonecutter[facing=north]")
d.set(9, T, 24, "iron_block"), d.set(9, T + 1, 24, "iron_block"), d.loot(9, T, 23, "treasure", "west"), d.set(9, T + 1, 23, "iron_block"), d.set(9, T, 22, "iron_block"), d.set(9, T + 1, 22, "iron_block")
d.set(8, T, 22, "iron_door[facing=west,half=lower,hinge=left,open=true]"), d.set(8, T + 1, 22, "iron_door[facing=west,half=upper,hinge=left,open=true]")
d.box(8, T, 22, 8, T + 1, 22, "air")
d.set(5, T, 16, "lectern[facing=north]"), d.set(3, T, 15, "barrel[facing=up]"), d.set(5, RF - 1, 21, "redstone_lamp")

# dispatch: a wall map of the city, two consoles, and switches for everything
MAP = ["gGGgwgy", "GyGrwGG", "yyyrwyG", "GrrrwrG"]
COLOUR = {"g": "green_concrete", "G": "gray_concrete", "y": "light_gray_concrete", "w": "blue_concrete", "r": "white_concrete"}
partition(22, T, 18, 28, 18, height=4, post=9)
for row, line in enumerate(MAP):
    for i, c in enumerate(line):
        d.set(22 + i, T + 3 - row, 18, COLOUR[c])
opening(27, T, 18)
for x, y in ((23, 2), (26, 1), (24, 1), (25, 3)):
    d.set(x, T + y, 19, "crimson_button[face=wall,facing=south]")
d.box(22, T, 24, 27, T, 24, "wood_slab[type=top]")
for x in range(23, 28):
    d.set(x, T + 1, 24, ["polished_blackstone", "redstone_lamp", "note_block", "redstone_lamp", "polished_blackstone"][x - 23])
    if x % 2:
        d.set(x, T + 1, 23, "lever[face=wall,facing=north]")
for x in (24, 27):
    chair(x, T, 22, "north") if x == 27 else chair(24, T, 23, "north")
d.set(22, T, 21, "wood_slab[type=top]"), d.set(22, T, 22, "wood"), d.set(22, T + 1, 22, "jukebox"), d.set(22, T + 1, 21, "stone_button[face=floor,facing=east]")
chair(23, T, 21, "east")
d.loot(28, T, 20, "books", "west"), d.set(28, T, 21, "barrel[facing=up]"), d.set(28, T + 1, 21, "potted_fern")
d.set(25, RF - 1, 21, "redstone_lamp")
# the men who slept here in the last week
d.bed(23, T, 15, "west", "blue"), d.bed(26, T, 15, "west", "gray"), d.set(27, T, 15, "candle[candles=1,lit=false]"), d.set(28, T, 15, "barrel[facing=up]")
d.set(28, T, 17, "barrel[facing=up]"), d.set(28, T + 1, 17, "blue_carpet")

# beams under the flat roofs
for x in (3, 6, 9, 22, 25, 28, 13, 18):
    for z in range(15, 25):
        if d.get(x, RF - 1, z) is None:
            d.set(x, RF - 1, z, log("wood_beam", "z"))
for z in (3, 6, 9, 12):
    for x in range(23, 29):
        if d.get(x, F2 - 1, z) is None:
            d.set(x, F2 - 1, z, log("wood_beam", "x"))
# skylights over the range
for z in (4, 8):
    d.box(24, F2 + 1, z - 1, 27, F2 + 1, z + 1, slab("trim"))
    d.box(25, F2, z, 26, F2, z, "glass"), d.clear(25, F2 + 1, z, 26, F2 + 1, z)
d.box(24, F2 + 1, 11, 24, F2 + 2, 11, "iron_block"), d.set(24, F2 + 3, 11, trap("iron", "south"))
# batons and rifles on the armoury wall
for x in (22, 23, 24, 26, 27):
    d.set(x, U + 1, 20, "tripwire_hook[facing=south]") if x != 22 else None
    d.set(x, U + 2, 20, "lever[face=wall,facing=south]")
# a rug and a peephole for the den
d.box(13, L, 22, 13, L, 24, "blue_carpet")

# ---------------------------------------------------------------- the red string

def thread(cells, y):
    """Redstone dust along these places, joined up as the game does."""
    cells = list(cells)
    for x, z in cells:
        state = {side: "side" if (x + dx, z + dz) in cells else "none" for side, (dx, dz) in
                 {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}.items()}
        if d.get(x, y, z) is None or d.get(x, y, z).startswith("wood_door"):
            if d.get(x, y, z) is None:
                d.set(x, y, z, join("redstone_wire", state))


thread([(8, 19), (8, 18), (8, 17), (8, 16), (9, 16)] + [(x, 16) for x in range(11, 20)] + [(19, 15), (19, 14)], U)
thread([(19, 14), (19, 15), (19, 16), (19, 17)][:3] + [(x, 16) for x in range(16, 19)] + [(16, 17)], T)
thread([(16, 19), (15, 19), (14, 19), (13, 19), (12, 19), (11, 19), (11, 20)], T)

# ---------------------------------------------------------------- roof

d.box(4, L, 16, 7, L, 18, "wood")                          # pigeon loft
d.box(4, L + 1, 16, 7, L + 1, 18, "wood_fence"), d.clear(5, L + 1, 17, 6, L + 1, 17)
d.box(3, L + 2, 15, 8, L + 2, 19, slab("roof"))
d.set(5, L + 1, 17, "hay_block"), d.set(6, L + 1, 17, "hay_block")
for x, z in ((24, 17), (26, 17)):
    d.box(x, L, z, x, L + 1, z, "iron_block"), d.set(x, L + 2, z, trap("iron", "south"))
d.box(13, L, 16, 15, L, 18, "trim"), d.box(13, L + 1, 16, 15, L + 1, 18, "glass"), d.box(14, L, 17, 14, L, 17, "glass")
d.clear(13, L, 16, 15, L + 1, 18)
d.box(24, L, 21, 26, L, 23, "wood_slab[type=bottom]"), d.set(27, L, 22, "barrel[facing=up]")

# ---------------------------------------------------------------- the grounds

d.box(23, 1, 28, 29, 1, 28, "wood_leaves[persistent=true]")
d.set(22, 1, 28, "trim"), d.box(22, 2, 28, 22, 11, 28, "wood_fence"), d.set(22, 12, 28, "trim_slab[type=bottom]")
for x, y in ((23, 11), (23, 10), (24, 11), (24, 10), (25, 11), (25, 10)):
    d.set(x, y, 28, "blue_wool" if y == 11 else "white_wool")
d.box(25, 1, 30, 27, 1, 30, "wood_slab[type=bottom]")
d.set(23, 1, 30, "azure_bluet"), d.set(29, 1, 30, "cornflower"), d.set(28, 1, 29, "cornflower"), d.set(24, 1, 29, "azure_bluet")
for z in range(14, 26):
    d.set(0, 1, z, "wood_leaves[persistent=true]"), d.set(31, 1, z, "wood_leaves[persistent=true]")
d.clear(0, 1, 23, 0, 1, 25), d.clear(31, 1, 23, 31, 1, 25)
for z in range(1, 13):                                     # a hedge along the cells, with something behind it
    d.set(0, 1, z, "wood_leaves[persistent=true]")
    d.set(0, 2, z, "wood_leaves[persistent=true]") if 5 <= z <= 11 else None
d.set(1, 1, 10, "wood_leaves[persistent=true]"), d.set(1, 1, 6, "fern")

d.save()
