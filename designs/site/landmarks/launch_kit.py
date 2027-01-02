"""What the buildings of the launch site share: the company's sign, lamps, railings, desks and consoles, clocks, suits and small vehicles."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import ORDER, SIDES, opposite, slab, stairs

WHITE, ORANGE, PALE, GREY, BLACK = "white_concrete", "orange_concrete", "light_gray_concrete", "gray_concrete", "black_concrete"
STEEL, QUARTZ = "polished_andesite", "smooth_quartz"
LAMP, BARS = "redstone_lamp", "iron_bars"
GRATING = "iron_trapdoor[facing=north,half=top,open=false]"


def chain(axis="y"):
    return f"iron_chain[axis={axis}]"


def lever(facing="north", face="floor"):
    return f"lever[face={face},facing={facing}]"


def button(facing="north", face="floor", material="stone"):
    return f"{material}_button[face={face},facing={facing}]"


def flap(facing, material="spruce", half="bottom"):
    """A trapdoor standing upright against the side it is hung on: a thin board whose face looks towards `facing`."""
    return f"{material}_trapdoor[facing={facing},half={half},open=true]"


def right(side):
    return ORDER[(ORDER.index(side) + 1) % 4]


class Pen:
    """Draws on one design."""

    def __init__(self, design):
        self.d = design

    def face(self, side, plane):
        """put(along, layer, out, block), where out 0 is the plane of this face and 1 stands before it."""
        dx, dz = SIDES[side]
        if dx:
            return lambda a, y, out, block: self.d.set(plane + dx * out, y, a, block)
        return lambda a, y, out, block: self.d.set(a, y, plane + dz * out, block)

    def disc(self, cx, y1, cz, radius, y2, block, inner=-1.0):
        self.d.cylinder(cx, y1, cz, radius, y2, block, inner=inner)

    def sign(self, put, a, y, width=5, high=7, out=0, colour=ORANGE, panel=None, margin=1):
        """An arrow pointing up through a line, its lower left corner at a, y. `panel` paints a board behind it."""
        middle, thick = width // 2, 1 if width >= 11 else 0
        big = width >= 11
        head, bar = (width - 3) // 2 if big else (width - 1) // 2, 2 if big else 1
        low = max(1, high // 4)
        if panel:
            for i in range(-margin, width + margin):
                for up in range(-margin, high + margin):
                    put(a + i, y + up, out, panel)
        for i in range(width):
            off = abs(i - middle)
            for up in range(high):
                down = high - 1 - up
                arrow = off <= thick or down < head and off <= down
                line = low <= up < low + bar and (off > thick + 1 or width < 7)
                if arrow or line:
                    put(a + i, y + up, out, colour)

    def clock(self, put, a, y, hour, minute, out=0, rim=GREY, face=WHITE):
        """A round face, seven wide, lower left corner at a, y. `hour` and `minute` are eighths of the way round, clockwise. Seen from
        in front, `put` must run from left to right."""
        ways = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
        for i in range(-3, 4):
            for j in range(-3, 4):
                far = math.hypot(i, j)
                if far < 3.3:
                    put(a + 3 + i, y + 3 + j, out, rim if far > 2.3 else face)
        put(a + 3, y + 3, out, BLACK)
        for n in (1, 2):
            i, j = ways[minute % 8]
            if n == 1 or not (i and j):
                put(a + 3 + i * n, y + 3 + j * n, out, BLACK)
        i, j = ways[hour % 8]
        put(a + 3 + i, y + 3 + j, out, ORANGE)

    def rail(self, x1, y, z1, x2, z2, block=BARS, only_empty=True):
        """A railing along a line, on top of layer y - 1."""
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if not only_empty or self.d.get(x, y, z) is None:
                    self.d.set(x, y, z, block)

    def lamp_post(self, x, y, z, high=5, arms=("north", "south")):
        d = self.d
        d.set(x, y, z, "polished_andesite")
        for up in range(1, high):
            d.set(x, y + up, z, "andesite_wall")
        d.set(x, y + high, z, GREY)
        for side in arms:
            dx, dz = SIDES[side]
            d.set(x + dx, y + high, z + dz, LAMP)

    def mast(self, x, y, z, high):
        """A floodlight mast: a slim pole with a rack of lamps."""
        d = self.d
        d.box(x, y, z, x, y + 1, z, GREY)
        d.box(x, y + 2, z, x, y + high - 3, z, "andesite_wall")
        d.box(x - 1, y + high - 2, z, x + 1, y + high - 1, z, LAMP)
        d.box(x, y + high - 2, z, x, y + high - 1, z, GREY)
        d.box(x - 1, y + high, z, x + 1, y + high, z, slab("polished_andesite"))

    def flight(self, x, y, z, facing, rise, width=1, material="polished_andesite"):
        """Like Design.flight, in stone, and open above the steps below ground too, where whatever is not drawn is earth."""
        d, (dx, dz), (wx, wz) = self.d, SIDES[facing], SIDES[right(facing)]
        d.flight(x, y, z, facing, rise, width=width, material=material, under=material)
        for w in range(width):
            for i in range(rise):
                for up in range(1, 5):
                    if y + i + up <= 0:
                        d.set(x + dx * i + wx * w, y + i + up, z + dz * i + wz * w, "air")

    # ---- Furniture

    def chair(self, x, y, z, facing, material="oak"):
        """A chair on which one sits looking towards `facing`."""
        self.d.set(x, y, z, stairs(material, opposite(facing)))

    def table(self, x1, y, z1, x2, z2, top="smooth_quartz_slab", thing=None):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                self.d.set(x, y, z, top + "[type=top]")
        if thing:
            self.d.set(x1, y + 1, z1, thing)

    def console(self, x, y, z, facing, number, chair="orange", screens=True):
        """One place at a row of consoles: the seat at x, y, z, the panel before it towards `facing`, and the screens behind that."""
        d, (dx, dz) = self.d, SIDES[facing]
        if chair:
            d.set(x, y, z, stairs({"orange": "waxed_cut_copper", "white": "smooth_quartz", "grey": "polished_deepslate"}.get(chair, chair), opposite(facing)))
        ax, az = x + dx, z + dz
        d.set(ax, y, az, WHITE)
        d.set(ax, y + 1, az, [lever(facing), button(facing), f"comparator[facing={opposite(facing)},mode=compare,powered=false]", button(facing, material="birch"), lever(facing),
                              f"repeater[facing={facing},delay=2,locked=false,powered=false]", "light_gray_carpet"][number * 5 % 7])
        if screens:
            bx, bz = x + 2 * dx, z + 2 * dz
            d.set(bx, y, bz, WHITE)
            d.set(bx, y + 1, bz, [BLACK, LAMP, "black_glazed_terracotta", BLACK, PALE, LAMP, f"observer[facing={opposite(facing)}]"][number * 3 % 7])

    def suit(self, x, y, z, facing, colour="white", hat=True):
        """An empty suit on its stand."""
        d = self.d
        d.set(x, y, z, colour + "_wool")
        if hat:
            d.set(x, y + 1, z, f"{colour}_stained_glass")
        else:
            d.set(x, y + 1, z, "white_wool")

    def crates(self, x, y, z, number=0):
        d = self.d
        kinds = ["barrel[facing=up]", "spruce_planks", "barrel[facing=north]", "stripped_spruce_log[axis=x]"]
        d.set(x, y, z, kinds[number % 4])
        d.set(x + 1, y, z, kinds[(number + 1) % 4])
        d.set(x, y + 1, z, kinds[(number + 2) % 4] if number % 3 else "orange_carpet")

    def cart(self, x, y, z, number=0):
        """A tool cart."""
        top = ["anvil[facing=east]", "smithing_table", "orange_carpet", "lectern[facing=south]", "flower_pot", "white_carpet"][number % 6]
        self.d.set(x, y, z, ["smithing_table", "crafting_table", "cartography_table", "fletching_table"][number % 4])
        if number % 2:
            self.d.set(x, y + 1, z, top if top != "smithing_table" else "white_carpet")

    def toilet(self, x, y, z, facing):
        self.d.set(x, y, z, stairs("smooth_quartz", opposite(facing)))
        self.d.set(x, y + 1, z, button(facing, "wall"))

    def tug(self, x, y, z, turns=0):
        """A small orange tractor, three wide and five long, its nose to the south before turning."""
        part = {}
        for i in (0, 2):
            for k in (1, 4):
                part[i, 0, k] = "polished_blackstone"
        for i in range(3):
            for k in range(5):
                part.setdefault((i, 0, k), GREY if k < 4 or i == 1 else GREY)
                part[i, 1, k] = ORANGE if k != 1 else ORANGE
        part[1, 1, 1] = stairs("polished_deepslate", "north")
        part[0, 1, 1] = part[2, 1, 1] = ORANGE
        part[1, 1, 2] = ORANGE
        part[1, 2, 2] = lever("south")
        part[0, 2, 0] = part[2, 2, 0] = LAMP
        part[0, 1, 4] = part[2, 1, 4] = LAMP
        part[1, 1, 4] = BARS
        self.d.paste(part, x, y, z, turns)
