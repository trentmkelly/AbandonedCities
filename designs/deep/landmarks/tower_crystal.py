import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log
from deep.crystal import Crystal

# Four crystals that grew out of one root and were hollowed out: a tall one with a flat on every floor, a lower one that leans the other way,
# a small one with a single room, and one that was left whole, for the light.
S = 13
d = Design("tower_crystal", "Crystal cluster", type="home", size=S, world="deep")
GLOW, PANE, DEEP_PANE, VIOLET = "sea_lantern", "light_blue_stained_glass", "cyan_stained_glass", "purple_stained_glass"

tall = Crystal((6.6, 0, 5.8), (4.2, 32, 4.6), 3.7, point=9, turn=12, uneven=(.3, 0, .4, -.1, .2, 0))
low = Crystal((7.6, 0, 7.6), (10.6, 21, 9.6), 2.9, point=6, turn=30, uneven=(0, .2, .1))
small = Crystal((4.4, 0, 8.6), (1.8, 14, 10.6), 2.5, point=5, turn=0)
whole = Crystal((9.4, 0, 3.6), (11.2, 12, 1.6), 1.7, point=4, turn=20)

# The ground, cracked open by what grew there
for x in range(S):
    for z in range(S):
        r = math.hypot(x - 6.3, z - 6.3)
        d.set(x, 0, z, "floor" if r < 5 else "paving_2" if r < 6.4 else "paving")



def cut(block, y, clear="white_stained_glass"):
    """A facet that turns to clear glass above this layer, where the light is."""
    return lambda px, py, pz: clear if py > y else block


whole.draw(d, ["amethyst_block", VIOLET, "amethyst_block", "magenta_stained_glass", "amethyst_block", VIOLET], core=GLOW)
rooms = []
for crystal, facets in ((small, [cut("wall", 10), PANE, "blue_ice", cut("wall", 9), PANE, cut("accent", 10)]),
                        (low, [cut("wall", 16), VIOLET, cut("accent", 16), cut("amethyst_block", 17, VIOLET), cut("wall", 16), "magenta_stained_glass"]),
                        (tall, [cut("wall", 27), PANE, cut("accent", 26), cut("wall", 25), DEEP_PANE, "packed_ice"])):
    rooms.append(crystal.draw(d, facets, high=32, hollow=True))
# Where they grew into each other, one room opens into the next
inside = {(x, y, z) for room in rooms for x, y, z in room}
for at in inside:
    d.clear(*at, *at)

# Floors. Each crystal is solid light above its highest room
FLOORS = [5, 10, 15, 20]
for x, y, z in inside:
    if y in FLOORS:
        d.set(x, y, z, "floor")
for x, y, z in rooms[2]:
    if y >= 25:
        d.set(x, y, z, "wall" if y == 25 else GLOW)
for x, y, z in rooms[1]:
    if y >= 16 and d.get(x, y, z) is None and (x, y, z) not in rooms[2]:
        d.set(x, y, z, GLOW)
for x, y, z in rooms[0]:
    if y >= 10 and (x, y, z) not in rooms[2]:
        d.set(x, y, z, GLOW)

# Stairs, now on this side and now on that, and beside them a wider gap to swim through
d.flight(7, 1, 8, "north", 5, material="trim", under=None)
d.flight(4, 6, 3, "south", 5, material="trim", under=None)
d.flight(7, 11, 8, "north", 5, material="trim", under=None)
d.flight(4, 16, 3, "south", 5, material="trim", under=None)
for y, x, z in ((5, 6, 6), (10, 5, 4), (15, 6, 6), (20, 5, 4)):
    d.clear(x, y, z, x, y, z + 1)

# The way in: a gap where two of them meet, and two higher up for whoever does not come on foot
d.clear(5, 1, 9, 7, 3, 12)
d.clear(6, 4, 11, 6, 4, 11)
for x in (4, 8):
    d.box(x, 1, 12, x, 2, 12, "roof")
    d.set(x, 3, 12, "amethyst_cluster[facing=up]")
d.box(5, 0, 11, 7, 0, 12, "paving_2")
d.clear(11, 11, 9, 12, 13, 10)
d.clear(4, 16, 9, 6, 17, 9)

# A crack of light runs down the blind side of the tall one
for y in range(2, 25):
    x = next(x for x in range(S) if d.get(x, y, 5) is not None)
    d.set(x, y, 5, GLOW)

LAMP = "waxed_copper_bulb[lit=true]"
# 0: the root, where the young ones are grown on
d.set(3, 1, 9, "roof")
d.set(3, 2, 9, "amethyst_cluster[facing=up]")
d.set(4, 1, 9, "amethyst_block")
d.set(4, 1, 8, "medium_amethyst_bud[facing=up]")
d.box(4, 1, 3, 6, 1, 3, "roof")
for x, bud in ((4, "small_amethyst_bud"), (5, "large_amethyst_bud"), (6, "amethyst_cluster")):
    d.set(x, 2, 3, bud + "[facing=up]")
d.set(4, 1, 5, "grindstone[face=floor,facing=east]")
d.set(9, 1, 8, "barrel[facing=up]")
d.set(9, 1, 9, "barrel[facing=west]")
d.set(9, 2, 9, "decorated_pot")
d.set(5, 5, 6, LAMP)

# 5: they ate and sat here, and a child slept in the small one
d.bed(2, 6, 9, "south", "cyan")
d.set(3, 6, 10, "amethyst_block")
d.set(3, 7, 10, "amethyst_cluster[facing=up]")
for x, z in ((8, 8), (9, 8), (8, 9), (9, 9)):
    d.set(x, 6, z, slab("trim", top=True))
d.set(8, 6, 7, stairs("wood", "north"))
d.set(9, 6, 7, stairs("wood", "north"))
d.set(8, 6, 10, stairs("wood", "south"))
d.set(9, 6, 10, stairs("wood", "south"))
d.set(9, 7, 9, "sea_pickle[pickles=3]")
d.set(8, 7, 8, "decorated_pot")
d.set(8, 6, 3, "barrel[facing=up]")
d.set(7, 6, 2, "waxed_copper_grate") if d.get(7, 6, 2) is None else None
d.set(6, 6, 3, "trim")
d.set(5, 6, 3, "trim")
d.set(5, 7, 3, "decorated_pot")
d.set(8, 10, 9, LAMP)

# 10: the bedroom, in violet light
d.bed(9, 11, 9, "south", "magenta")
d.bed(8, 11, 9, "south", "magenta")
d.set(10, 11, 8, "amethyst_block")
d.set(10, 12, 8, "amethyst_cluster[facing=up]")
d.loot(8, 11, 3, "home", "west")
d.set(8, 11, 4, "wood_shelf[facing=west]")
d.set(6, 11, 3, stairs("wood", "north"))
d.set(3, 11, 7, "trim_wall")
d.set(3, 12, 7, slab("trim"))
d.set(6, 15, 4, LAMP)

# 15: shelves to the ceiling
for z in (3, 4, 6):
    d.set(8, 16, z, "chiseled_bookshelf[facing=west]")
    d.set(8, 17, z, "chiseled_bookshelf[facing=west]")
d.loot(8, 16, 5, "records", "west")
d.set(8, 17, 5, slab("trim"))
d.set(6, 16, 3, "lectern[facing=south]")
d.set(3, 16, 7, stairs("wood", "west"))
d.set(6, 20, 4, LAMP)

# 20: nothing but a couch, a harp of copper bars, and the light overhead
d.set(3, 21, 4, "waxed_copper_bars")
d.set(3, 22, 4, "waxed_copper_bars")
d.set(3, 21, 3, "roof")
for x in (6, 7):
    d.set(x, 21, 3, stairs("wood", "north"))
d.set(8, 21, 3, stairs("wood", "east"))
d.set(8, 21, 4, stairs("wood", "east"))
for x, z in ((5, 5), (6, 5), (5, 6), (6, 6)):
    d.set(x, 25, z, DEEP_PANE)
d.save()
