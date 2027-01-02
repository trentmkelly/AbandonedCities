"""What the two cooling towers share: the curve, the legs, the basin, the spray deck and the long ladder."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import SIDES, opposite, slab, stairs

C = 24                                   # The middle of the plot, both ways
FOOT, DECK, WAIST, RIM = 8, 9, 57, 76    # Layers: lower edge of the shell, spray deck, narrowest place, upper edge
NARROW, BEND = 13.5, 43                  # The hyperbola: its smallest radius, and how slowly it opens

SHELL, RING, STEEL, LAMP, BARS = "smooth_stone", "stone", "polished_andesite", "redstone_lamp", "iron_bars"
LEG = "stone"
WHITE, BLUE = "white_concrete", "light_blue_concrete"
GRATE = "iron_trapdoor[facing=north,half=top,open=false]"
PIPE_X = 31                              # Where the big pipe comes in from the south


def radius(y):
    return NARROW * math.sqrt(1 + ((y - WAIST) / BEND) ** 2)


def far(x, z):
    return math.hypot(x - C, z - C)


def disc(d, y, inner, outer, block, sector=None):
    """A flat ring: every block whose middle lies between these distances. `sector` is a test on x and z."""
    for x in range(d.size):
        for z in range(d.size):
            if inner < far(x, z) <= outer and (sector is None or sector(x, z)):
                d.set(x, y, z, block)


def spot(angle, r):
    """A block at this angle (degrees, 0 is east, 90 south) and distance."""
    a = math.radians(angle)
    return round(C + r * math.cos(a)), round(C + r * math.sin(a))


def rings(y):
    return RING if y in (FOOT, FOOT + 1) or y % 9 == 4 else SHELL


def shell(d, low, high, paint=rings, until=None):
    """The concrete skin, worked out for every half layer so that the curve runs in slabs. `until` gives the last layer at each angle."""
    for y in range(low, high + 1):
        for x in range(d.size):
            for z in range(d.size):
                r = far(x, z)
                if r > 24 or r < 11 or until and y > until(math.degrees(math.atan2(z - C, x - C)) % 360):
                    continue
                halves = [radius(y + part) - 1.02 < r <= radius(y + part) for part in (0.25, 0.75)]
                block = paint(y)
                if all(halves) or any(halves) and block != SHELL:
                    d.set(x, y, z, block)
                elif halves[0]:
                    d.set(x, y, z, slab("smooth_stone"))
                elif halves[1]:
                    d.set(x, y, z, slab("smooth_stone", top=True))


def legs(d, pairs=12):
    """Slanting legs in a zigzag, from a ring on the ground up to the lower edge of the shell."""
    disc(d, 0, 20.2, 23.9, "paving")
    step = 360 / pairs
    for k in range(pairs):
        for turn in (-1, 1):
            for y in range(1, FOOT):
                up = (y - 0.5) / (FOOT - 1)
                r = radius(0) - 0.2 + (radius(FOOT) - 0.6 - radius(0)) * up
                x, z = spot((k + 0.5) * step + turn * (0.06 + 0.88 * up) * step / 2, r)
                d.box(x, y, z, x, min(y + 1, FOOT - 1), z, LEG)        # Two high, so that they touch by more than an edge
        x, z = spot((k + 0.5) * step, radius(0) - 0.2)
        d.set(x, 1, z, LEG)
    disc(d, FOOT, radius(FOOT) - 1.8, radius(FOOT) + 0.7, RING)
    disc(d, FOOT + 1, radius(FOOT) - 1.8, radius(FOOT) + 0.2, RING)


def round_pipe(d, x, y, z1, z2, material="polished_andesite", flange=None):
    """A pipe three blocks thick along z."""
    for z in range(min(z1, z2), max(z1, z2) + 1):
        joint = flange and (z - min(z1, z2)) % 6 == 2
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                block = flange if joint else material
                if dx and dy and not joint:
                    block = stairs(material, "east" if dx < 0 else "west", top=dy < 0)
                d.set(x + dx, y + dy, z, block)


def basin(d, water=True):
    """A round pool, three deep, with a cross of walkways."""
    disc(d, -3, -1, 19, RING)
    for y in (-2, -1):
        disc(d, y, -1, 18.4, "water" if water else "air")
        disc(d, y, 18.4, 19.6, RING)
    disc(d, 0, -1, 18.4, "water" if water else "air")
    disc(d, 0, 18.4, 20.2, "polished_andesite")
    for a in range(5, 44):
        for side in (-1, 0, 1):
            for x, z in ((a, C + side), (C + side, a)):
                if far(x, z) < 18.5:
                    d.set(x, 0, z, "smooth_stone" if side else "polished_andesite")
                    if a % 4 == 0 and side:
                        d.set(x, -1, z, "stone_brick_wall")
                        d.set(x, -2, z, "stone_brick_wall")
                    elif water and not side:
                        d.set(x, -1, z, slab("smooth_stone", top=True))


BEAMS = (3, 9, 15, 21, 27, 33, 39, 45)
HOLE = 6.2                               # The round opening in the middle of the deck


def deck(d, water=True, built=lambda x, z: True, grates=lambda x, z: True, edge=19.4):
    """The grid that spread the warm water: beams on thin posts, gratings and openings, a round channel, and a hole to look up through."""
    for x in range(d.size):
        for z in range(d.size):
            r = far(x, z)
            if r > edge:
                continue
            if x in BEAMS and z in BEAMS and r > HOLE + 1:
                bottom = -2
                for y in range(bottom, DECK):
                    d.set(x, y, z, RING)
            if r <= HOLE or not built(x, z):
                continue
            main = x in BEAMS or z in BEAMS
            middle = x % 6 == 0 or z % 6 == 0
            walk = abs(x - C) <= 1 or abs(z - C) <= 1
            if walk:
                d.set(x, DECK, z, "smooth_stone" if x == C or z == C else STEEL)
                if min(abs(x - C), abs(z - C)) == 0:
                    d.set(x, DECK - 1, z, slab("polished_andesite", top=True))
            elif main:
                d.set(x, DECK, z, STEEL)
                d.set(x, DECK - 1, z, slab("polished_andesite", top=True) if (x not in BEAMS or z not in BEAMS) else RING)
            elif middle:
                d.set(x, DECK, z, slab("polished_andesite", top=True))
                if x % 6 == 0 and z % 6 == 0:
                    d.set(x, DECK - 1, z, "hopper[facing=down]")
            elif grates(x, z) and ((x % 6 > 3) != (x % 6 == 0)) == (z % 6 > 3):
                d.set(x, DECK, z, GRATE)
    solid = lambda x, z: built(x, z)
    disc(d, DECK - 1, 6.2, 9.9, STEEL, solid)
    disc(d, DECK, 6.2, 9.9, STEEL, solid)
    disc(d, DECK, 7.3, 8.8, "water" if water else "air", lambda x, z: built(x, z) and min(abs(x - C), abs(z - C)) > 1)
    disc(d, DECK + 1, HOLE, 7.3, BARS, solid)
    # Posts around the hole
    for k in range(8):
        x, z = spot(22.5 + 45 * k, 7)
        if built(x, z):
            d.box(x, -2, z, x, DECK - 1, z, RING)
            d.set(x, DECK + 1, z, STEEL)
            d.set(x, DECK + 2, z, LAMP)
            d.set(x, DECK + 3, z, slab("polished_andesite"))


def deck_ladder(d, built=True):
    """From the northern walkway up through the hole."""
    d.box(C, 1, C - 7, C, DECK, C - 7, STEEL)
    for y in range(1, DECK + 1):
        d.set(C, y, C - 6, "ladder[facing=south]")
    d.clear(C, DECK + 1, C - 7, C, DECK + 1, C - 7)
    d.set(C - 1, DECK + 2, C - 7, None)


def riser(d, finished=True):
    """The pipe from the south, which turns up inside and ends in an open box on the deck."""
    round_pipe(d, PIPE_X, 2, 48, 35, flange="light_gray_concrete")
    for z in (46, 40):
        for dx in (-2, 2):
            d.box(PIPE_X + dx, 0, z, PIPE_X + dx, 2, z, "polished_andesite")
    top = DECK + 1 if finished else 5
    d.box(PIPE_X - 1, -2, 34, PIPE_X + 1, top, 36, "polished_andesite")
    d.box(PIPE_X - 1, 5, 34, PIPE_X + 1, 5, 36, "light_gray_concrete")
    if finished:
        d.walls(PIPE_X - 1, DECK + 1, 34, PIPE_X + 1, DECK + 1, 36, "light_gray_concrete")
        d.box(PIPE_X, DECK, 27, PIPE_X, DECK, 35, "water")
        d.box(PIPE_X, DECK - 1, 27, PIPE_X, DECK - 1, 35, STEEL)
        for x in (PIPE_X - 1, PIPE_X + 1):
            for z in range(27, 36):
                if far(x, z) > 8.8:
                    d.set(x, DECK, z, STEEL)
        d.set(PIPE_X, DECK + 1, 34, "air")
        d.set(PIPE_X, DECK + 1, 35, "air")
        d.box(PIPE_X - 1, DECK + 1, 31, PIPE_X + 1, DECK + 1, 31, slab("polished_andesite"))
    d.mark(PIPE_X, 2, 48, "pipe", "south")


def deck_stair(d):
    """Outside, on the east: up to a doorway in the shell, on the level of the deck."""
    for i in range(DECK):
        z = 34 - i
        for x in (45, 46):
            d.set(x, 1 + i, z, stairs("polished_andesite", "north"))
            if i:
                d.set(x, i, z, slab("polished_andesite", top=True) if i % 4 else "polished_andesite")
        for x in (44, 47):
            d.set(x, 1 + i, z, "polished_andesite" if x == 47 else None)
            d.set(x, 2 + i, z, BARS)
        if i in (4, 8):
            d.box(47, 0, z, 47, i, z, "polished_andesite")
            d.box(45, 0, z, 45, i, z, RING) if i == 8 else None
    for x in range(43, 48):
        for z in range(22, 26):
            if far(x, z) > 19.4:
                d.set(x, DECK, z, "polished_andesite" if x == 47 or z == 22 else GRATE)
                if x == 47 or z == 22 and x > 44:
                    d.set(x, DECK + 1, z, BARS)
    for z in (22, 25):
        d.box(47, 0, z, 47, DECK - 1, z, RING)
    for x in range(42, 46):
        for y in range(DECK + 1, DECK + 5):
            for z in range(22, 27):
                if d.get(x, y, z) or x == 44:
                    d.set(x, y, z, "air" if 23 <= z <= 25 and y < DECK + 4 else STEEL if x >= 43 else None)
        for z in (23, 24, 25):
            if d.get(x, DECK, z) is None or x < 44:
                d.set(x, DECK, z, STEEL)
    d.set(45, DECK + 3, 24, None)
    d.set(44, DECK + 4, 24, LAMP)
    d.set(47, DECK + 2, 22, LAMP)


def long_ladder(d, stages, top, lane=(23, 25)):
    """Up the outside on the west, following the curve: caged ladders that change sides at every resting platform. `stages` are the layers of
    the platforms; the last climb ends level with layer `top`. Returns the x of the last ladder."""
    def hold(y):
        """How far west the block behind the ladder lies on this layer. Above the waist it hangs out as far as the rim does."""
        if y < FOOT:
            return C - 21
        return C - math.floor(radius(y)) if y < WAIST else C - math.floor(radius(top))

    floors = [0, *stages, top]
    for n, (low, high) in enumerate(zip(floors, floors[1:])):
        z = lane[n % 2]
        for y in range(low + 1, high + 1):
            x = hold(y)
            for inner in range(x, C - 11):                             # Whatever gap the skin leaves behind the ladder
                if inner > x and (y < WAIST or d.get(inner, y, z)):
                    break
                d.set(inner, y, z, STEEL if y < FOOT or y >= WAIST else rings(y))
            if y > low + 1 and hold(y - 1) < x:                        # Room for the head where the wall steps back
                d.clear(x - 2, y, z, x - 2, y + 2, z)
            d.set(x - 1, y, z, "ladder[facing=west]")
            if y > low + 2 and y < high and hold(y - 2) == x:           # Where the wall steps back, so must the climber
                hoop = y % 3 == 0
                d.set(x - 2, y, z, BARS)
                if hoop:
                    for dz in (-1, 1):
                        d.set(x - 2, y, z + dz, BARS)
                        if d.get(x - 1, y, z + dz) is None:
                            d.set(x - 1, y, z + dz, BARS)
    for n, y in enumerate(stages):
        x = min(hold(y), hold(y + 1))
        came, goes = lane[n % 2], lane[(n + 1) % 2]
        for px in range(x - 4, C - 11):
            for z in range(lane[0] - 2, lane[1] + 3):
                if d.get(px, y, z) is None or "slab" in d.get(px, y, z):
                    if far(px, z) > radius(y) - 0.5:
                        d.set(px, y, z, "polished_andesite" if px == x - 4 or z in (lane[0] - 2, lane[1] + 2) else GRATE)
        for z in range(lane[0] - 2, lane[1] + 3):
            d.set(x - 4, y + 1, z, BARS)
        for px in range(x - 4, x + 3):
            for z in (lane[0] - 2, lane[1] + 2):
                if d.get(px, y + 1, z) is None:
                    d.set(px, y + 1, z, BARS)
        d.set(x - 4, y + 2, lane[0] - 2, LAMP)
        # Brackets
        for z in (lane[0] - 2, lane[1] + 2):
            for i in range(1, 4):
                for px in range(x - 4 + i, C - 11):
                    if d.get(px, y - i, z):
                        break
                    if px == x - 4 + i:
                        d.set(px, y - i, z, stairs("polished_andesite", "east", top=True))
        # The way through the platform, and room to stand
        for px in range(hold(y - 1) - 1, hold(y) - 1):
            d.clear(px, y, came, px, y + 2, came)
        d.set(hold(y) - 1, y, came, "ladder[facing=west]")
        for px in range(x - 3, hold(y + 1)):
            for z in range(lane[0] - 1, lane[1] + 2):
                for up in (1, 2):
                    block = d.get(px, y + up, z)
                    if block and "ladder" not in block:
                        d.set(px, y + up, z, None)
                        d.blocks.pop((px, y + up, z), None)
    return hold(top) - 1


def rim_walk(d):
    """A path two blocks wide all around the upper edge."""
    r = radius(RIM)
    disc(d, RIM, r - 1.2, r + 1.9, STEEL)
    disc(d, RIM - 1, r - 1.2, r + 0.9, RING)
    disc(d, RIM + 1, r - 1.2, r - 0.2, "stone_brick_wall")
    disc(d, RIM + 1, r + 1.0, r + 1.9, BARS)
    for k in range(16):
        x, z = spot(11.25 + 22.5 * k, r + 1.3)
        if d.get(x, RIM + 1, z):
            d.set(x, RIM + 1, z, STEEL)
            d.set(x, RIM + 2, z, LAMP)


def lamps(d, layers, count=16, offset=11.25):
    """Lamps set into the skin, which show on both sides."""
    for y in layers:
        for k in range(count):
            x, z = spot(offset + 360 / count * k, radius(y + 0.5) - 0.5)
            d.set(x, y, z, LAMP)
