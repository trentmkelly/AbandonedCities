"""A three-bay fire station under a crow-stepped gable, with a hose tower that doubles as stair and lookout.

Ground: engine hall, watch room, gym in the annexe behind, drill yard. First floor (layer 7): mess, kitchen with a roof
terrace, washroom, chief's office. Attic (layer 12): dormitory and the model town. The pole drops through both floors.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log, split, join

d = Design("fire_station", "Fire station", entrance=23)
S = d.size
F1, F2, TOP = 7, 12, 24       # floors of the mess, the dormitory and the lookout
TX1, TZ1, TX2, TZ2 = 20, 17, 26, 23    # the tower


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
        if block is None:
            return
        x, z = self.at(a, out)
        if block == "":
            d.blocks.pop((x, y, z), None)
            return
        name, state = split(block)
        state = {self.map.get(k, k): self.map.get(v, v) for k, v in state.items()}
        if "axis" in state and self.side in ("east", "west"):
            state["axis"] = {"x": "z", "z": "x"}.get(state["axis"], state["axis"])
        d.set(x, y, z, join(name, state))

    def box(self, a1, y1, a2, y2, out, block):
        for a in range(a1, a2 + 1):
            for y in range(y1, y2 + 1):
                self.set(a, y, out, block)

    def window(self, a1, y1, a2, y2, glass="glass_pane", sill=True, arch=True, mullion=None):
        """An opening with a projecting sill and a head of carved stone."""
        self.box(a1, y1, a2, y2, 0, glass)
        if mullion is not None:
            self.box(mullion, y1, mullion, y2, 0, "trim_wall")
        if sill:
            for a in range(a1, a2 + 1):
                self.set(a, y1 - 1, 1, stairs("trim", "north", top=True))
        if arch and a2 - a1 >= 2:
            self.set(a1, y2, 0, stairs("trim", "west", top=True))
            self.set(a2, y2, 0, stairs("trim", "east", top=True))
        self.box(a1, y2 + 1, a2, y2 + 1, 0, "trim")


def chair(x, y, z, facing, material="wood"):
    """A chair whose back is towards `facing`."""
    d.set(x, y, z, stairs(material, facing))


def table(x, y, z, top="wood_pressure_plate", leg="wood_fence"):
    d.set(x, y, z, leg)
    d.set(x, y + 1, z, top)


# ---------------------------------------------------------------- the ground

d.box(0, 0, 0, S - 1, 0, S - 1, "paving")
for z in range(22, S):                                   # apron: three lanes of asphalt between paving
    for lane in (3, 9, 15):
        d.box(lane, 0, z, lane + 4, 0, z, "road")
for lane in (3, 9, 15):                                  # keep-clear hatching
    for i in range(5):
        for z in range(23, 27):
            if (i + z) % 4 == 0:
                d.set(lane + i, 0, z, "yellow_terracotta")
d.box(0, 0, 0, 0, 0, 21, "grass")
d.box(27, 0, 0, 27, 0, 15, "grass")
d.box(12, 0, 0, 26, 0, 6, "cobbles")
d.box(2, 0, 8, 19, 0, 20, "light_gray_concrete")          # hall
for x in (2, 8, 14):
    d.box(x, 0, 8, x, 0, 21, "white_concrete")
d.box(19, 0, 8, 19, 0, 21, "white_concrete")
d.box(21, 0, 8, 25, 0, 16, "floor")
d.box(21, 0, 8, 25, 0, 10, "polished_diorite")
d.box(21, 0, 18, 25, 0, 22, "polished_andesite")
d.box(2, 0, 2, 10, 0, 6, "floor")

# ---------------------------------------------------------------- walls of the main block

X1, Z1, X2, Z2 = 1, 7, 26, 21
d.walls(X1, 1, Z1, X2, F2, Z2, "wall")
d.walls(X1, 1, Z1, X2, 1, Z2, "foundation")
d.box(20, 1, 8, 20, F2 - 1, 16, "wall")                    # between hall and east rooms
d.box(X1, F1, Z1, X2, F1, Z2, "floor")
d.box(X1, F2, Z1, X2, F2, Z2, "floor")
d.walls(X1, F1, Z1, X2, F1, Z2, "trim")
d.walls(X1, F2, Z1, X2, F2, Z2, "trim")
d.walls(X1, F2 + 1, Z1, X2, F2 + 1, Z2, "wall")


def main_roof(z):
    return F2 + 1 + min(z - 6, 22 - z)


def cross_roof(x):
    return F2 + 1 + 7 - abs(x - 11)


# Gable ends, with a purlin line
for x in (X1, X2):
    for z in range(Z1, Z2 + 1):
        d.box(x, F2 + 1, z, x, main_roof(z) - 1, z, "wall")

# The roof itself: one long ridge, and a cross gable towards the street
for x in range(0, S):
    for z in range(6, 23):
        if x >= TX1 and z >= TZ1:
            continue
        main, cross = main_roof(z), cross_roof(x) if 4 <= x <= 18 and z >= 14 else -1
        if cross > main:
            block = slab("roof") if x == 11 else stairs("roof", "east" if x < 11 else "west")
            d.set(x, cross, z, block)
        elif 4 <= x <= 18 and z == 22:
            continue
        elif z == 14:
            d.set(x, main, z, "roof")
            d.set(x, main + 1, z, slab("roof"))
        else:
            d.set(x, main, z, stairs("roof", "south" if z < 14 else "north"))

# ---------------------------------------------------------------- street front

south = Face("south", Z2)
for a in (1, 2, 8, 14):                                    # piers between the bays, full height
    south.box(a, 1, a, F2 - 1, 1, "accent" if a != 1 else "wall")
    south.set(a, 1, 1, "foundation")
    south.set(a, F1 - 1, 1, "trim")
    south.set(a, F2 - 1, 1, "trim")
d.box(1, F1, 22, 19, F1, 22, "trim")
d.box(1, F2, 22, 19, F2, 22, "trim")
for lane in (3, 9, 15):
    south.box(lane, 1, lane + 4, 5, 0, "")
    south.box(lane, 6, lane + 4, 6, 1, "wall")               # flat arch with a keystone
    south.set(lane + 2, 6, 1, "trim")
    south.set(lane, 5, 1, stairs("trim", "west", top=True))
    south.set(lane + 4, 5, 1, stairs("trim", "east", top=True))
    # upstairs windows
    south.window(lane + 1, F1 + 2, lane + 3, F1 + 4, arch=True)
    south.box(lane + 1, F1 + 4, lane + 3, F1 + 4, 0, "glass_pane")
    south.set(lane + 1, F1 + 4, 0, stairs("trim", "west", top=True))
    south.set(lane + 3, F1 + 4, 0, stairs("trim", "east", top=True))


def bay_door(lane, bottom):
    """A folding door in red, closed from layer `bottom` up."""
    for i in range(5):
        for y in range(bottom, 7):
            block = "red_concrete"
            if i in (1, 3) and y in (3, 4):
                block = "gray_stained_glass_pane"
            elif i in (1, 3) and y == 2 or i == 2 and y < 6:
                block = "red_terracotta"
            d.set(lane + i, y, 21, block)
    if bottom == 1:
        d.set(lane + 1, 2, 22, "polished_blackstone_button[face=wall,facing=south]")
        d.set(lane + 3, 2, 22, "polished_blackstone_button[face=wall,facing=south]")


bay_door(3, 1)
bay_door(9, 5)
bay_door(15, 5)

# The crow-stepped gable, with the old fire bell in its top
for x in range(3, 20):
    k = abs(x - 11)
    top = 15 if k > 6 else 17 if k > 4 else 19 if k > 2 else 22
    d.box(x, F2 + 1, 22, x, top, 22, "wall")
    d.set(x, top + 1, 22, slab("trim"))
    if k in (8, 6, 4):
        d.set(x, top, 22, "trim")
d.box(9, 22, 22, 13, 22, 22, "trim")
d.set(11, 23, 22, "trim")
d.set(11, 24, 22, "trim_wall")
for y in (20, 21):
    d.clear(10, y, 22, 12, y, 22)
d.set(10, 21, 22, stairs("trim", "west", top=True))
d.set(12, 21, 22, stairs("trim", "east", top=True))
d.set(11, 21, 22, "bell[attachment=ceiling,facing=south]")
gable = Face("south", 22)
gable.window(8, 14, 14, 17, glass="glass_pane", sill=True, arch=False)
for y in (14, 15, 16, 17):
    for x in (10, 12):
        d.set(x, y, 22, "trim_wall")
d.box(9, 18, 22, 13, 18, 22, "glass_pane")
d.set(8, 18, 22, "trim"), d.set(14, 18, 22, "trim")
d.set(9, 18, 22, stairs("trim", "west", top=True)), d.set(13, 18, 22, stairs("trim", "east", top=True))
d.box(9, 19, 22, 13, 19, 22, "trim")
d.clear(4, F2 + 1, 21, 18, F2 + 1, 21)

# ---------------------------------------------------------------- west side, with the chimney of the mess

west = Face("west", X1)
for a in (7, 14, 21):
    west.box(a, 1, a, F2 - 1, 1, "accent")
    west.set(a, 1, 1, "foundation")
    west.set(a, F2 - 1, 1, "trim")
west.box(7, F1, 21, F1, 1, "trim")
west.box(7, F2, 21, F2, 1, "trim")
for a in (9, 16):
    west.window(a, 3, a + 3, 5, mullion=None)
west.window(9, F1 + 2, 12, F1 + 4)
west.box(16, 1, 19, F2, 1, None)
west.window(12, 14, 13, 16, arch=False)
west.window(15, 14, 16, 16, arch=False)
west.window(14, 18, 14, 19, arch=False, sill=False)
# chimney breast upstairs, standing on corbels
d.box(0, F1, 16, 0, F2, 18, "wall")
for z in (16, 17, 18):
    d.set(0, F1 - 1, z, stairs("trim", "east", top=True))
d.box(0, F2, 16, 0, F2, 18, "trim")
d.box(0, F2 + 1, 17, 0, 22, 18, "wall")
d.set(0, F2 + 1, 16, stairs("trim", "south"))
d.box(0, 23, 17, 0, 23, 18, "trim")
d.set(0, 24, 17, "trim_wall"), d.set(0, 24, 18, "trim_wall")

# ---------------------------------------------------------------- east side, behind the tower

east = Face("east", X2)
east.box(7, 1, 7, F2 - 1, 1, "accent")
east.set(7, 1, 1, "foundation")
east.box(7, F1, 16, F1, 1, "trim")
east.box(7, F2, 16, F2, 1, "trim")
east.window(9, 4, 10, 5, arch=False)
east.window(13, 2, 15, 5)
east.window(9, F1 + 2, 10, F1 + 4, arch=False)
east.window(13, F1 + 2, 15, F1 + 4)
east.window(11, 14, 13, 16)
east.set(14, 18, 0, "glass_pane")

# ---------------------------------------------------------------- the back

north = Face("north", Z1)
north.box(26, 1, 26, F2 - 1, 1, "accent")
north.set(26, 1, 1, "foundation")
north.box(12, F1, 26, F1, 1, "trim")
north.box(1, F2, 26, F2, 1, "trim")
for a in (2, 8):
    north.window(a, F1 + 2, a + 1, F1 + 4, arch=False)
for a in (12, 17, 22):
    north.window(a, F1 + 2, a + 2, F1 + 4)
north.window(22, 4, 24, 5, arch=False)
north.window(13, 3, 14, 5, arch=False)


def dormer(cx):
    """A little gabled window in the back slope of the roof."""
    for z in range(8, 13):
        h = main_roof(z)
        for x in (cx - 1, cx, cx + 1):
            if x == cx and h <= 17:
                d.blocks.pop((x, h, z), None)
        for x in (cx - 1, cx + 1):
            for y in range(h, 17):
                d.set(x, y, z, "wall")
    d.set(cx, 14, 8, "trim")
    d.set(cx, 15, 8, "glass_pane"), d.set(cx, 16, 8, "glass_pane")
    for z in range(7, 13):
        for dx, y in ((2, 16), (1, 17)):
            if y > main_roof(z):
                d.set(cx - dx, y, z, stairs("roof", "east"))
                d.set(cx + dx, y, z, stairs("roof", "west"))
        if 18 >= main_roof(z):
            d.set(cx, 18, z, slab("roof"))
    d.set(cx, 17, 8, "wall")


dormer(5)
dormer(12)
dormer(22)

# ---------------------------------------------------------------- hose tower

d.clear(TX1, 1, TZ1, TX2, TOP + 8, TZ2)
d.walls(TX1, 1, TZ1, TX2, TOP - 1, TZ2, "wall")
d.walls(TX1, 1, TZ1, TX2, 1, TZ2, "foundation")
for x in (TX1, TX2):
    for z in (TZ1, TZ2):
        d.box(x, 2, z, x, TOP - 1, z, "accent")
for y in (F1, F2, 18):
    d.walls(TX1, y, TZ1, TX2, y, TZ2, "trim")

RING = ([(21 + i, 18) for i in range(5)] + [(25, 19 + i) for i in range(4)] + [(24 - i, 22) for i in range(4)] + [(21, 21 - i) for i in range(3)])
UP = ["east"] * 4 + ["south"] * 4 + ["west"] * 4 + ["north"] * 4     # the way to walk on, from each place in the ring
FLIGHTS = [  # place in the ring, layer, step or landing
    (3, 1, 1), (4, 1, 0), (5, 2, 1), (6, 3, 1), (7, 4, 1), (8, 4, 0), (9, 5, 1), (10, 6, 1), (11, 7, 1)] + [
    (i, F1, 0) for i in (12, 13, 14, 15, 0)] + [
    (1, 8, 1), (2, 9, 1), (3, 10, 1), (4, 10, 0), (5, 11, 1), (6, 12, 1)] + [(i, F2, 0) for i in (7, 8, 9, 10, 11, 12, 13, 14, 15, 0)] + [
    (1, 13, 1), (2, 14, 1), (3, 15, 1), (4, 15, 0), (5, 16, 1), (6, 17, 1), (7, 18, 1), (8, 18, 0),
    (9, 19, 1), (10, 20, 1), (11, 21, 1), (12, 21, 0), (13, 22, 1), (14, 23, 1), (15, 24, 1)]

# lookout first, so that the stairs can cut through it
d.box(TX1 - 1, TOP, TZ1 - 1, TX2 + 1, TOP, TZ2 + 1, "trim")
d.box(21, TOP, 18, 25, TOP, 22, "floor")
for i in (12, 13, 14, 15):
    x, z = RING[i]
    d.clear(x, TOP, z, x, TOP, z)
for i, y, step in FLIGHTS:
    x, z = RING[i]
    if step:
        d.set(x, y, z, stairs("wood", UP[i]))
        d.set(x, y - 1, z, stairs("wood", {"north": "south", "south": "north", "east": "west", "west": "east"}[UP[i]], top=True)
              if y > 1 else None)
    else:
        d.set(x, y, z, slab("wood", top=True))

# hoses hang from a grid of beams, all round the well: they are the railing
d.box(22, TOP - 1, 19, 24, TOP - 1, 21, "wood_beam[axis=x]")
LOOSE = "[east=false,north=false,south=false,west=false]"
hoses = {(22, 19): 4, (23, 19): 8, (24, 19): 6, (24, 20): 9, (24, 21): 5, (23, 21): 8, (22, 21): 7, (22, 20): 6}
for n, ((x, z), end) in enumerate(hoses.items()):
    d.box(x, end, z, x, TOP - 2, z, ("birch_fence" if n % 3 else "mangrove_fence") + LOOSE)
d.set(23, 0, 20, "iron_trapdoor[facing=south,half=top,open=false]")
d.dig(23, -1, 20, 23, -1, 20)

tower_s, tower_e = Face("south", TZ2), Face("east", TX2)
tower_w, tower_n = Face("west", TX1), Face("north", TZ1)
# One tall slot of glass on both street sides, between ribs, shows the hoses
for face, a in ((tower_s, 23), (tower_e, 20)):
    for y in range(9, 18):
        face.set(a, y, 0, "glass_pane")
        face.set(a - 1, y, 0, "trim")
        face.set(a + 1, y, 0, "trim")
    face.set(a, F2, 0, "glass_pane")
    face.set(a, 8, 1, stairs("trim", "north", top=True))
for face, a in ((tower_s, 23), (tower_e, 20), (tower_w, 20), (tower_n, 23)):      # louvres high up, to let the damp out
    for i in (-1, 0, 1):
        for y in (20, 21, 22):
            face.set(a + i, y, 0, trap("wood", "south", "top" if y % 2 else "bottom", False))
        face.set(a + i, 19, 1, stairs("trim", "north", top=True))
        face.set(a + i, 23, 0, "trim")
tower_e.window(20, 3, 20, 5, arch=False)

# corbels under the gallery
for a in range(TX1 - 1, TX2 + 2):
    d.set(a, TOP - 1, TZ1 - 1, stairs("trim", "south", top=True))
    d.set(a, TOP - 1, TZ2 + 1, stairs("trim", "north", top=True))
for a in range(TZ1, TZ2 + 1):
    d.set(TX1 - 1, TOP - 1, a, stairs("trim", "east", top=True))
    d.set(TX2 + 1, TOP - 1, a, stairs("trim", "west", top=True))
# gallery
d.walls(TX1 - 1, TOP + 1, TZ1 - 1, TX2 + 1, TOP + 1, TZ2 + 1, "trim_wall")
for x in (TX1, TX2):
    for z in (TZ1, TZ2):
        d.box(x, TOP + 1, z, x, TOP + 4, z, "accent")
        for dx, dz, side in ((1 if x == TX1 else -1, 0, "west" if x == TX1 else "east"), (0, 1 if z == TZ1 else -1, "north" if z == TZ1 else "south")):
            d.set(x + dx, TOP + 4, z + dz, stairs("trim", side, top=True))
d.walls(TX1, TOP + 5, TZ1, TX2, TOP + 5, TZ2, "trim")
d.box(TX1 + 1, TOP + 5, TZ1 + 1, TX2 - 1, TOP + 5, TZ2 - 1, "wood")
# a steep cap with a flared foot
y = TOP + 5
for i, rise in enumerate((1, 2, 2, 3)):
    a, b, c, e = TX1 - 1 + i, TZ1 - 1 + i, TX2 + 1 - i, TZ2 + 1 - i
    for up in range(rise):
        last = up == rise - 1
        if i < 3:
            d.box(a + 1, y + 1, b + 1, c - 1, y + 1, e - 1, "wood")      # nobody can get in there, so leave no gap
        for x in range(a, c + 1):
            for z in range(b, e + 1):
                if x in (a, c) or z in (b, e):
                    side = "south" if z == b else "north" if z == e else "east" if x == a else "west"
                    d.set(x, y, z, stairs("roof", side) if last else "roof")
        y += 1
d.box(TX1 + 3, y, TZ1 + 3, TX1 + 3, y, TZ1 + 3, "trim")
d.set(23, y + 1, 20, "trim_wall")
d.set(23, y + 2, 20, "lightning_rod[facing=up,powered=false]")
d.set(23, y + 3, 20, "lightning_rod[facing=up,powered=false]")
# watchman's things
d.set(23, TOP + 4, 20, "bell[attachment=ceiling,facing=south]")
for z in (19, 20, 21):
    d.set(22, TOP + 1, z, "wood_fence")
d.set(22, TOP + 1, 22, "wood_fence")
chair(25, TOP + 1, 21, "south")
d.set(25, TOP + 1, 18, "cartography_table")
d.loot(24, TOP + 1, 18, "tools", "south")

# front door in the foot of the tower
d.clear(22, 1, 23, 24, 5, 23)
for x in (22, 24):
    d.box(x, 1, 23, x, 4, 23, "trim")
    d.box(x, 1, 24, x, 3, 24, "trim_wall")
d.door(23, 1, 23, "north")
d.set(23, 3, 23, "glass_pane")
d.set(23, 4, 23, "glass_pane")
d.box(22, 5, 23, 24, 5, 23, "trim")
d.box(22, 4, 24, 24, 4, 24, "trim")
for x in (21, 25):
    d.set(x, 4, 24, stairs("trim", "east" if x == 21 else "west", top=True))
d.box(21, 5, 24, 25, 5, 24, slab("trim"))
d.set(23, 5, 24, "red_concrete")
d.set(23, 6, 24, slab("trim"))

# Doors out of the tower
for y in (1, F1 + 1, F2 + 1):
    for z in (19, 20):
        d.clear(TX1, y, z, TX1, y + 2 if y != F2 + 1 else y + 1, z)
d.box(TX1, 4, 19, TX1, 4, 20, "trim")
d.clear(23, 1, 17, 23, 2, 17)
d.door(23, 1, 17, "north", open=False)


# ---------------------------------------------------------------- the annexe and its terrace

d.walls(1, 1, 1, 11, F1, 6, "wall")
d.walls(1, 1, 1, 11, 1, 6, "foundation")
d.box(1, 1, 7, 11, F1 - 1, 7, "wall")
d.box(1, F1, 1, 11, F1, 6, "trim")
d.box(2, F1, 2, 10, F1, 6, "paving")
d.clear(2, 1, 2, 10, F1 - 1, 6)
ann_n, ann_w = Face("north", 1), Face("west", 1)
for a in (1, 6, 11):
    ann_n.box(a, 1, a, F1 - 1, 1, "accent")
    ann_n.set(a, 1, 1, "foundation")
for a in range(1, 12):
    ann_n.set(a, F1, 1, stairs("trim", "north", top=True))
for a in (2, 7):
    ann_n.window(a, 3, a + 3, 5)
ann_w.window(3, 3, 5, 5)
ann_w.box(1, 1, 1, F1 - 1, 1, "accent")
ann_w.set(1, 1, 1, "foundation")
d.box(0, F1, 1, 0, F1, 6, stairs("trim", "east", top=True))
ann_e = Face("east", 11)
ann_e.window(2, 3, 4, 5)
d.walls(1, F1 + 1, 1, 11, F1 + 1, 7, "trim_wall")
d.clear(2, F1 + 1, 7, 10, F1 + 1, 7)
north.box(2, F1 + 1, 11, F1 + 1, 0, "wall")
d.clear(1, F1 + 1, 6, 1, F1 + 1, 6), d.set(1, F1 + 1, 6, "trim_wall")
for x in (1, 11):
    d.box(x, F1 + 1, 7, x, F1 + 4, 7, "wall")

for x, z, top in ((0, 0, F1 - 1), (27, 6, F2 - 1)):        # close the corners where two piers meet
    d.box(x, 1, z, x, top, z, "accent")
    d.set(x, 1, z, "foundation")
    d.set(x, top + 1, z, "trim")
d.box(27, F2, 6, 27, F2, 7, "trim"), d.set(27, F1, 6, "trim")

# iron stair from the yard up to the terrace
d.flight(17, 1, 6, "west", 7, material="trim", under=None)
for i in range(7):
    x = 17 - i
    d.box(x, i + 1, 5, x, i + 2, 5, "iron_bars")
    if i in (2, 5):
        d.box(x, 1, 6, x, i, 6, "trim_wall")
        d.box(x, 1, 5, x, i, 5, "trim_wall")
d.clear(11, F1 + 1, 5, 11, F1 + 1, 6)
d.set(11, F1 + 1, 5, "trim_wall")
d.set(12, F1 + 1, 7, "wall")

# door from the kitchen, and what the crew built out here
d.door(5, F1 + 1, 7, "south", hinge="right", open=True)
d.door(6, F1 + 1, 7, "south", hinge="left", open=True)
d.set(2, F1 + 1, 2, "smoker[facing=east]")                 # barbecue
d.set(2, F1 + 1, 3, "campfire[facing=east,lit=false]")
d.set(2, F1 + 1, 4, "barrel[facing=up]")
for x in (6, 7):
    table(x, F1 + 1, 3)
for x in (6, 7):
    chair(x, F1 + 1, 2, "north")
    chair(x, F1 + 1, 4, "south")
d.box(8, F1 + 1, 3, 8, F1 + 3, 3, "wood_fence")
for x in range(6, 11):
    for z in range(1, 6):
        if abs(x - 8) + abs(z - 3) <= 2:
            d.set(x, F1 + 4, z, "red_wool" if (x + z) % 2 else "white_wool")
d.set(8, F1 + 5, 3, "red_carpet")
for x, plant in ((9, "potted_red_tulip"), (10, "potted_fern")):
    d.set(x, F1 + 1, 6, plant)
d.set(10, F1 + 1, 2, "composter[level=8]"), d.set(10, F1 + 2, 2, "oxeye_daisy")

# gym in the annexe: a punch bag, a bench press, weights, a mat
d.clear(5, 1, 7, 6, 3, 7)
d.box(5, 4, 7, 6, 4, 7, "trim")
d.box(7, 1, 3, 9, 1, 5, "blue_carpet")
d.set(3, F1 - 1, 5, "iron_chain[axis=y]"), d.set(3, F1 - 2, 5, "iron_chain[axis=y]"), d.box(3, 3, 5, 3, 4, 5, "red_wool")
for x in (3, 5):
    d.set(x, 1, 3, "blackstone_slab[type=bottom]")
    d.set(x, 1, 2, "blackstone_stairs[facing=north]")
    d.set(x - 1, 1, 2, "iron_bars"), d.set(x + 1, 1, 2, "iron_bars")
    d.set(x - 1, 2, 2, "polished_blackstone_wall"), d.set(x + 1, 2, 2, "polished_blackstone_wall")
d.box(10, 1, 2, 10, 1, 4, "wood_slab[type=top]")
for z in (2, 3, 4):
    d.set(10, 2, z, ["heavy_core", "polished_blackstone_button[face=floor,facing=east]", "black_candle[candles=3,lit=false]"][z - 2])
d.box(8, 1, 6, 10, 1, 6, "wood_slab[type=bottom]")
d.box(2, 1, 6, 2, 2, 6, "barrel[facing=south]")

# ---------------------------------------------------------------- drill yard

d.box(12, 1, 0, 26, 2, 0, "wall")
d.box(12, 3, 0, 26, 3, 0, slab("trim"))
d.box(26, 1, 0, 26, 2, 5, "wall")
d.box(26, 3, 0, 26, 3, 5, slab("trim"))
for x, z in ((12, 0), (17, 0), (21, 0), (26, 0), (26, 6)):
    d.box(x, 1, z, x, 3, z, "accent")
    d.set(x, 4, z, slab("trim"))
d.clear(18, 1, 0, 20, 3, 0)
d.box(18, 1, 0, 19, 1, 0, "wood_fence_gate[facing=south,open=true]")
d.set(20, 1, 0, "wood_fence_gate[facing=south,open=true]")
# water tank on legs, with the drill hydrant below it
for x in (22, 24):
    for z in (1, 3):
        d.box(x, 1, z, x, 4, z, "wood_fence")
d.box(22, 5, 1, 24, 5, 3, "wood")
d.box(22, 6, 1, 24, 7, 3, "wood_beam[axis=y]")
d.set(23, 7, 2, "water_cauldron[level=3]")
d.box(22, 8, 1, 24, 8, 3, slab("roof")), d.set(23, 8, 2, "roof"), d.set(23, 9, 2, slab("roof"))
d.box(23, 1, 2, 23, 4, 2, "iron_chain[axis=y]")
# hydrant and targets for hose practice
d.set(21, 1, 4, "red_nether_brick_wall"), d.set(21, 2, 4, "red_candle[candles=1,lit=false]")
for z in (2, 4):
    d.set(13, 1, z, "wood_fence"), d.set(13, 2, z, "target")
# the station dog
d.box(24, 1, 5, 25, 1, 5, "wood_slab[type=bottom]")
d.set(25, 1, 5, "wood"), d.set(24, 1, 5, "wood"), d.set(24, 1, 6, "wood"), d.clear(25, 1, 6, 25, 1, 6)
d.set(25, 1, 6, "hay_block[axis=x]")
d.clear(24, 1, 5, 25, 2, 6)
for x in (22, 24):
    d.set(x, 1, 6, "wood")
d.set(23, 1, 6, "red_carpet")
for x, side in ((22, "east"), (24, "west")):
    d.set(x, 2, 6, stairs("roof", side))
d.set(23, 2, 6, slab("roof", top=True))
d.set(23, 1, 5, "wood_trapdoor[facing=north,half=bottom,open=false]")
d.set(22, 1, 5, "cauldron"), d.set(24, 1, 5, "bone_block[axis=x]")
d.clear(23, 1, 5, 24, 1, 5)
d.set(14, 1, 1, "barrel[facing=up]"), d.set(15, 1, 1, "barrel[facing=south]"), d.set(14, 2, 1, "barrel[facing=south]")
d.set(16, 1, 1, "composter")
d.door(19, 1, 7, "south", open=True)
d.set(19, 3, 7, "glass_pane")
d.set(19, 4, 6, slab("trim")), d.set(18, 4, 6, slab("trim")), d.set(20, 4, 6, slab("trim"))

# ---------------------------------------------------------------- engine hall

for x in (8, 14):                                          # columns and beams
    d.box(x, 1, 13, x, F1 - 1, 13, "accent")
    d.set(x, 1, 13, "trim")
    d.box(x, F1 - 1, 8, x, F1 - 1, 20, log("wood_beam", "z"))
    d.set(x, F1 - 2, 12, stairs("wood", "south", top=True)), d.set(x, F1 - 2, 14, stairs("wood", "north", top=True))
d.box(2, F1 - 1, 13, 19, F1 - 1, 13, log("wood_beam", "x"))
for x in (5, 11, 17):
    for z in (11, 17):
        d.set(x, F1 - 1, z, "redstone_lamp")


def engine(x, z):
    """A pumper three wide and eleven long; its nose at z, facing south."""
    def side(l, y, block, hub=None):
        for w in (0, 2):
            d.set(x + w, y, z - l, block)
            if hub:
                d.set(x - 1 if w == 0 else x + 3, y, z - l, hub + f"[face=wall,facing={'west' if w == 0 else 'east'}]")
    red, steel, tyre = "red_concrete", "iron_block", "black_concrete"
    for l in range(11):
        d.box(x, 1, z - l, x + 2, 1, z - l, "gray_concrete" if l == 0 else red)
        d.set(x + 1, 1, z - l, "gray_concrete")
    for l in (2, 8):
        side(l, 1, tyre, "stone_button")
    # cab, hollow, with a seat at the wheel
    d.box(x, 2, z, x + 2, 2, z, red)
    d.box(x, 3, z, x + 2, 3, z, "light_blue_stained_glass")
    side(1, 2, "white_concrete"), side(1, 3, "light_blue_stained_glass")
    side(3, 2, "white_concrete"), side(3, 3, "light_blue_stained_glass")
    d.set(x, 2, z - 2, "white_concrete"), d.set(x, 3, z - 2, "light_blue_stained_glass")
    d.set(x + 2, 2, z - 2, "iron_door[facing=west,half=lower,hinge=left,open=true]")
    d.set(x + 2, 3, z - 2, "iron_door[facing=west,half=upper,hinge=left,open=true]")
    d.clear(x + 1, 2, z - 3, x + 1, 3, z - 1)
    d.set(x + 1, 2, z - 3, "blackstone_stairs[facing=north]")
    d.set(x + 1, 2, z - 1, "lever[face=wall,facing=north]")
    # body: pump panel, then lockers with roller shutters
    d.box(x, 2, z - 10, x + 2, 3, z - 4, red)
    side(4, 2, "polished_blackstone", "stone_button"), side(4, 3, "polished_blackstone", "lever")
    for l in (5, 6, 8, 9):
        side(l, 2, steel)
        side(l, 3, steel)
    side(7, 2, "white_concrete"), side(10, 2, "white_concrete")
    d.box(x, 2, z - 10, x + 2, 2, z - 10, "white_concrete")
    # roof: lights, horns, ladder, hose bed
    d.box(x, 4, z - 3, x + 2, 4, z, "red_carpet")
    for w in (0, 2):
        d.set(x + w, 4, z - 1, "blue_candle[candles=4,lit=false]")
    for l in range(4, 11):
        d.set(x, 4, z - l, "rail[shape=north_south]")
        d.set(x + 1, 4, z - l, "white_carpet" if l > 4 else "dispenser[facing=south]")
        d.set(x + 2, 4, z - l, "rail[shape=north_south]")
    # front: headlamps, grille
    d.set(x + 1, 2, z, "white_concrete")
    d.set(x, 2, z + 1, "stone_button[face=wall,facing=south]"), d.set(x + 2, 2, z + 1, "stone_button[face=wall,facing=south]")
    d.set(x + 1, 1, z + 1, trap("iron", "south", open=True))
    # back: ladder, lamps
    d.set(x + 1, 2, z - 11, "ladder[facing=north]"), d.set(x + 1, 3, z - 11, "ladder[facing=north]"), d.set(x + 1, 1, z - 11, "ladder[facing=north]")


engine(10, 24)


def steamer(x, z):
    """The first engine of the brigade: a horse-drawn steam pump, polished every Sunday."""
    brass, wood = "waxed_copper_block", "mangrove_planks"
    d.box(x - 2, 1, z - 3, x + 2, 1, z + 4, "red_carpet")
    d.box(x - 1, 2, z - 1, x + 1, 2, z + 2, "mangrove_slab[type=top]")
    for w, side in ((-1, "west"), (1, "east")):
        for dz in (-1, 0):                                  # big back wheels, small front ones
            for y in (1, 2):
                d.set(x + w * 2, y, z + dz - 0, f"mangrove_trapdoor[facing={side},half=bottom,open=true]")
        d.set(x + w * 2, 1, z + 2, f"mangrove_trapdoor[facing={side},half=bottom,open=true]")
        d.set(x + w, 1, z + 2, "black_concrete"), d.set(x + w, 1, z, "black_concrete"), d.set(x + w, 1, z - 1, "black_concrete")
        d.set(x + w, 2, z, wood), d.set(x + w, 2, z - 1, wood)
    d.box(x, 1, z - 2, x, 1, z - 2, "blackstone")
    d.set(x, 2, z - 2, "furnace[facing=north,lit=false]"), d.set(x, 3, z - 2, brass), d.set(x, 4, z - 2, "waxed_cut_copper")
    d.set(x, 5, z - 2, "lightning_rod[facing=up,powered=false]")
    d.set(x, 2, z - 1, brass), d.set(x, 3, z - 1, "waxed_copper_bulb[lit=false]"), d.set(x, 3, z, "lightning_rod[facing=south,powered=false]")
    d.set(x, 2, z, wood), d.set(x, 2, z + 1, wood), d.set(x, 2, z + 2, wood)
    d.set(x, 3, z + 1, "barrel[facing=east]")
    for w in (-1, 0, 1):
        d.set(x + w, 3, z + 2, "mangrove_stairs[facing=north]")
    d.set(x, 1, z + 3, "mangrove_fence"), d.set(x, 1, z + 4, "mangrove_fence")
    d.set(x - 1, 3, z + 1, "bell[attachment=floor,facing=south]")


steamer(5, 15)
for x in (3, 7):
    d.set(x, 1, 20, "iron_bars"), d.set(x, 1, 11, "iron_bars")

# workshop along the west wall of the hall, behind the old pump
d.set(2, 1, 8, "smithing_table"), d.set(2, 1, 9, "wood_slab[type=top]"), d.set(2, 1, 10, "wood_slab[type=top]")
d.set(3, 1, 8, "anvil[facing=east]"), d.set(2, 2, 10, "grindstone[face=floor,facing=east]")
d.loot(2, 2, 9, "tools", "east")
d.set(2, 1, 11, "barrel[facing=up]"), d.set(2, 1, 12, "barrel[facing=up]"), d.set(2, 2, 12, "barrel[facing=east]")

# turnout coats on their pegs, boots below
d.box(14, 1, 8, 14, 3, 11, "wood")
d.box(14, 4, 8, 14, 4, 11, slab("wood"))
for z in (8, 9, 10, 11):
    d.set(13, 3, z, "yellow_wall_banner[facing=west]")
    if z != 10:
        d.set(13, 1, z, "polished_blackstone_button[face=floor,facing=west]")
d.set(9, 1, 8, "barrel[facing=up]"), d.set(10, 1, 8, "barrel[facing=up]"), d.set(10, 2, 8, "barrel[facing=up]"), d.set(9, 2, 8, "red_carpet")
d.set(11, 1, 8, "wood_fence"), d.set(11, 2, 8, "wood_pressure_plate")
# the empty third bay: oil on the floor, one coat left lying, wheel chocks
for x, z in ((16, 15), (17, 15), (17, 16), (16, 18)):
    d.set(x, 0, z, "gray_concrete")
d.set(15, 1, 20, "polished_blackstone_slab[type=bottom]"), d.set(19, 1, 17, "polished_blackstone_slab[type=bottom]")
d.set(16, 1, 17, "yellow_carpet")
for z in (14, 15, 16):
    d.set(19, 1, z, "wood_slab[type=bottom]") if z == 16 else None

# the pole, all the way from the attic, and a landing pad with some give in it
PX, PZ = 17, 10
for y in (F1, F2):
    d.clear(PX - 1, y, PZ - 1, PX + 1, y, PZ + 1)
for x in range(PX - 1, PX + 2):
    for z in range(PZ - 1, PZ + 2):
        d.set(x, 0, z, "slime_block")
        d.set(x, 1, z, "red_carpet")

# watch room
d.box(21, 1, 11, 25, F1 - 1, 11, "wall")
d.box(20, 2, 13, 20, 3, 15, "glass_pane")
d.set(21, 1, 12, "wood"), d.set(22, 1, 12, "wood_slab[type=top]"), d.set(23, 1, 12, "wood_slab[type=top]"), d.set(24, 1, 12, "wood_slab[type=top]"), d.set(25, 1, 12, "wood")
d.set(21, 2, 12, "bookshelf"), d.set(25, 2, 12, "note_block"), d.set(22, 2, 12, "stone_button[face=floor,facing=north]")
d.set(24, 2, 12, "bell[attachment=floor,facing=south]")
d.box(22, 3, 11, 24, 4, 11, "redstone_lamp")               # the call board
for x in (22, 23, 24):
    d.set(x, 2, 11, "polished_blackstone")
    d.set(x, 3, 12, "lever[face=wall,facing=south]") if x != 23 else None
chair(23, 1, 13, "south")
d.set(21, 1, 14, "cartography_table"), d.set(21, 1, 15, "lectern[facing=south]")
d.loot(25, 1, 15, "office", "west")
d.set(25, 1, 14, "red_wool"), d.set(25, 1, 16, "potted_fern")
d.set(23, F1 - 1, 14, "redstone_lamp")

# washroom downstairs
d.door(20, 1, 9, "east")
d.set(25, 1, 8, "quartz_stairs[facing=east]"), d.set(25, 1, 10, "quartz_stairs[facing=east]")
d.box(24, 1, 9, 25, 2, 9, "wood")
d.set(22, 1, 8, "cauldron"), d.set(21, 1, 8, "smooth_quartz_slab[type=top]")
d.box(21, 2, 7, 22, 3, 7, "light_gray_stained_glass")
d.set(23, F1 - 1, 9, "redstone_lamp")

# foot of the tower: the porch mat, a coat stand, drain under the hoses
d.set(23, 1, 22, "gray_carpet")
d.set(25, 1, 22, "wood_slab[type=bottom]")

# ---------------------------------------------------------------- first floor

def partition(x1, y, z1, x2, height, z2, post=4, panel="calcite"):
    """An inside wall: boarded below, plastered above, with a post every few blocks."""
    n = 0
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for up in range(height):
                d.set(x, y + up, z, log("wood_beam") if n % post == 0 or (x, z) == (x2, z2) else "wood" if up == 0 else panel)
            n += 1



G = F1 + 1
partition(2, G, 13, 15, 4, 13)
partition(10, G, 8, 10, 4, 12, 9)
partition(15, G, 8, 15, 4, 12, 9)
d.clear(3, G, 13, 8, G + 2, 13)
d.door(12, G, 13, "north")
for x in (3, 8, 13, 18):                                   # ceiling beams of the mess
    d.box(x, F2 - 1, 14, x, F2 - 1, 20, log("wood_beam", "z"))
# kitchen
for x in (2, 3, 4):
    d.set(x, G, 8, "smooth_quartz")
d.set(3, G, 8, "cauldron")
d.set(7, G, 8, "smooth_quartz"), d.set(8, G, 8, "smooth_quartz"), d.set(9, G, 8, "barrel[facing=up]")
d.set(2, G, 9, "smooth_quartz"), d.set(2, G, 10, "smoker[facing=east]"), d.set(2, G, 11, "furnace[facing=east]"), d.set(2, G, 12, "smooth_quartz")
d.set(2, G + 2, 10, trap("iron", "east", "top")), d.set(2, G + 2, 11, trap("iron", "east", "top"))
d.box(2, G + 3, 10, 2, G + 3, 11, "iron_bars")
d.set(2, G + 1, 12, "potted_red_mushroom"), d.set(2, G + 1, 9, "stone_pressure_plate")
d.set(9, G, 10, "iron_block"), d.set(9, G + 1, 10, "iron_block")   # the icebox
d.loot(9, G, 11, "kitchen", "west")
d.box(5, G, 13, 6, G, 13, "wood_slab[type=top]")          # serving hatch
d.set(5, G + 1, 13, "cake[bites=3]")
d.set(3, G + 2, 13, stairs("wood", "west", top=True)), d.set(8, G + 2, 13, stairs("wood", "east", top=True))
# the long table, laid for eight; the last meal is still on it
for x in range(6, 13):
    d.set(x, G, 17, "wood_slab[type=top]")
    if x % 2 == 0:
        d.set(x, G + 1, 17, "light_weighted_pressure_plate" if x == 8 else "heavy_weighted_pressure_plate")
    chair(x, G, 16, "north") if x % 2 == 0 else None
    chair(x, G, 18, "south") if x % 2 == 0 and x != 10 else None
d.set(9, G + 1, 17, "candle[candles=3,lit=false]"), d.set(11, G + 1, 17, "potted_oxeye_daisy")
chair(11, G, 19, "east")                                   # one was pushed back in a hurry
chair(13, G, 17, "east")
# hearth
d.set(1, G, 17, "campfire[facing=east,lit=false]")
for z in (16, 18):
    d.box(2, G, z, 2, G + 1, z, "trim")
d.box(2, G + 2, 16, 2, G + 2, 18, "trim_slab[type=bottom]")
d.box(1, G + 1, 17, 1, G + 2, 17, "coal_block")
d.box(1, G + 2, 17, 1, F2 - 1, 17, "wall")
d.set(2, G + 3, 17, "bell[attachment=floor,facing=east]"), d.set(2, G + 3, 16, "potted_cactus")
d.box(3, G, 16, 4, G, 18, "red_carpet")
d.set(3, G, 19, stairs("wood", "south")), d.set(4, G, 15, stairs("wood", "north"))
d.box(2, G, 20, 2, G + 2, 20, "bookshelf"), d.set(2, G, 14, "bookshelf"), d.set(2, G + 1, 14, "bookshelf")
# corner by the tower door: sofa, cards, the piano
for x in (15, 16, 17):
    d.set(x, G, 20, "red_wool" if x == 15 else "mangrove_stairs[facing=south]")
d.set(14, G, 20, "red_wool")
d.set(15, G, 20, "mangrove_stairs[facing=south]"), d.set(18, G, 20, "red_wool")
table(16, G, 18)
d.set(14, G, 14, "note_block"), d.set(13, G, 14, "note_block"), d.set(12, G, 14, None)
d.set(13, G + 1, 14, trap("wood", "north", open=False)), d.set(14, G + 1, 14, trap("wood", "north", open=False))
d.set(14, G, 15, "wood_slab[type=bottom]")
# washroom
for x in (11, 13):
    d.set(x, G, 8, "quartz_stairs[facing=north]")
d.box(12, G, 8, 12, G + 1, 9, "white_concrete")
d.box(14, G, 9, 14, G, 12, "smooth_quartz_slab[type=top]")
d.set(14, G, 10, "cauldron"), d.set(14, G, 12, "cauldron")
d.box(11, F1, 8, 14, F1, 12, "polished_diorite")
d.set(11, G, 11, "polished_diorite_slab[type=bottom]"), d.set(11, G + 2, 11, "tripwire_hook[facing=east]")
# pole lobby: rails on three sides
def rail(y):
    for x in range(PX - 1, PX + 2):
        for z in range(PZ - 1, PZ + 2):
            pass
    for z in range(PZ - 1, PZ + 2):
        d.set(PX + 2, y, z, "iron_bars") if y == G else d.set(PX + 2, y, z, "wood_fence")
    for x in range(PX - 1, PX + 3):
        d.set(x, y, PZ - 2, "iron_bars" if y == G else "wood_fence")
rail(G)
# chief's office and the little room behind it
partition(21, G, 11, 25, 4, 11, 9)
d.door(20, G, 13, "east")
d.door(22, G, 11, "north")
d.box(22, G, 15, 24, G, 15, "wood_slab[type=top]")
d.set(22, G, 15, "wood"), d.set(24, G, 15, "wood")
chair(23, G, 16, "south", "mangrove"), d.set(24, G + 1, 15, "bell[attachment=floor,facing=south]"), d.set(22, G + 1, 15, "candle[candles=1,lit=false]")
chair(23, G, 13, "north")
d.box(25, G, 12, 25, G + 1, 12, "bookshelf"), d.loot(24, G, 12, "office", "south"), d.set(24, G + 1, 12, "potted_fern")
d.box(21, G, 16, 21, G + 2, 16, "bookshelf")
d.box(22, G, 13, 24, G, 14, "red_carpet"), chair(23, G, 13, "north")
d.bed(24, G, 9, "north", "red"), d.set(25, G, 8, "wood_slab[type=top]"), d.set(25, G + 1, 8, "candle[lit=false]")
d.loot(21, G, 8, "home", "south"), d.set(25, G, 10, "wood_stairs[facing=east]")

# ---------------------------------------------------------------- dormitory under the roof

A = F2 + 1
for x in (8, 14):                                          # collar beams and posts
    for z in range(8, 21):
        if max(main_roof(z), cross_roof(x) if z > 14 else 0) > 17:
            d.set(x, 17, z, log("wood_beam", "z"))
rail(A)
for y in range(1, 17):
    d.set(PX, y, PZ, "waxed_lightning_rod[facing=up,powered=false]")
def locker(x, z, facing, top="barrel[facing=up]"):
    """A tall narrow cupboard."""
    d.set(x, A, z, f"barrel[facing={facing}]")
    d.set(x, A + 1, z, top)


for n, x in enumerate((2, 4, 7, 9, 11, 14)):               # six beds along the back, in pairs under the dormers
    d.bed(x, A, 9, "north", "white" if n in (1, 4) else "red")
for x in (3, 10):
    d.set(x, A, 8, "wood_slab[type=top]")
d.set(8, A, 8, "wood_slab[type=top]")
d.set(3, A + 1, 8, "candle[candles=2,lit=false]"), d.set(8, A + 1, 8, "potted_dandelion")
d.box(6, A, 8, 6, A, 10, "wood"), d.box(6, A + 1, 8, 6, A + 1, 10, "wood_fence")
d.box(13, A, 8, 13, A, 10, "wood"), d.box(13, A + 1, 8, 13, A + 1, 10, "wood_fence")
d.set(15, A, 8, "barrel[facing=south]")
d.loot(4, A, 11, "home", "south"), d.set(2, A, 11, "barrel[facing=up]"), d.set(9, A, 11, "barrel[facing=up]")
d.set(7, A, 11, "wood_slab[type=bottom]"), d.set(11, A, 11, "polished_blackstone_button[face=floor,facing=north]")
d.set(5, A, 10, "blue_carpet")
for x, colour in ((3, "white"), (5, "red")):               # two more under the front slope
    d.bed(x, A, 19, "south", colour)
d.set(4, A, 20, "wood_slab[type=top]"), d.set(4, A + 1, 20, "candle[lit=false]")
d.set(5, A, 18, "barrel[facing=up]"), d.set(2, A, 20, "barrel[facing=north]")
# lockers against the partition, with coats
for z in (15, 16):
    d.set(19, A, z, "barrel[facing=west]"), d.set(19, A + 1, z, "barrel[facing=west]")
d.set(19, A + 2, 12, "yellow_wall_banner[facing=west]"), d.set(19, A + 2, 14, "yellow_wall_banner[facing=west]")
# an iron stove in the middle, its flue going out through the ridge
d.set(11, A, 14, "blast_furnace[facing=south,lit=false]")
for y in range(A + 1, 23):
    d.set(11, y, 14, "polished_blackstone_wall")
d.set(11, 23, 14, "polished_blackstone_slab[type=bottom]")
d.box(10, F2, 13, 12, F2, 15, "stone_bricks")
chair(9, A, 14, "west"), chair(13, A, 14, "east"), chair(12, A, 16, "south")
# the window over the street: a bench in the bay, a game of draughts, books
d.box(9, A, 21, 13, A, 21, slab("wood", top=False))
for x in (8, 14):
    d.box(x, A, 21, x, A + 1, 21, "bookshelf")
    d.set(x, A + 2, 21, slab("wood"))
table(11, A, 19, "polished_blackstone_pressure_plate")
chair(10, A, 19, "west"), chair(12, A, 19, "east")
d.box(16, A, 20, 17, A, 20, "barrel[facing=north]"), d.set(16, A + 1, 20, "white_wool")
d.box(2, A, 14, 2, A, 15, "wood_slab[type=top]"), chair(3, A, 14, "east"), d.set(2, A + 1, 15, "candle[lit=false]")
# the model town the night shift built
for z in range(8, 17):
    for y in range(A, main_roof(z)):
        d.set(20, y, z, log("wood_beam") if z in (8, 12, 14, 16) else "wood" if y == A or y > A + 3 else "calcite")
d.clear(20, A, 13, 20, A + 1, 13)
d.door(20, A, 13, "east", open=True)
d.box(22, A, 10, 24, A, 14, "moss_block")
for x in range(22, 25):
    for z in range(10, 15):
        d.set(x, A + 1, z, "gray_carpet" if x == 23 or z == 12 else None)
MODEL = {(22, 10): "stonecutter[facing=east]", (24, 10): "brick_wall", (22, 11): "brown_mushroom", (24, 11): "candle[candles=4,lit=false]",
         (22, 13): "red_nether_brick_wall", (24, 13): "bell[attachment=floor,facing=east]", (22, 14): "lightning_rod[facing=up,powered=false]", (24, 14): "potted_oak_sapling"}
for (x, z), block in MODEL.items():                        # the mill, a chimney, the station itself, the church...
    d.set(x, A + 1, z, block)
d.loot(25, A, 9, "books", "west")
d.set(21, A, 16, "barrel[facing=up]"), d.set(25, A, 16, "barrel[facing=up]"), d.set(24, A, 16, "crafting_table")
chair(22, A, 16, "south")

# ---------------------------------------------------------------- street furniture

d.set(1, 1, 25, "red_nether_brick_wall"), d.set(1, 2, 25, "red_candle[candles=1,lit=false]")
d.box(26, 0, 25, 27, 0, 27, "grass"), d.box(26, 1, 25, 27, 1, 27, "wood_leaves[persistent=true]")
d.box(20, 1, 25, 21, 1, 25, "wood_slab[type=bottom]")
d.box(27, 1, 8, 27, 1, 16, "wood_leaves[persistent=true]")
d.box(0, 1, 8, 0, 1, 13, "wood_leaves[persistent=true]")

d.save()
