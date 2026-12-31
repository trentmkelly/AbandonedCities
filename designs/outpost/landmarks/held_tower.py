"""The shooting tower: a thin shaft with a winding stair and a head too large for it. Whoever climbs has to pass every slit; whoever stands
at the top sees the whole road, and through the trapdoors in the overhang also those who thought they were hidden below.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_tower", "Shooting tower", type="pillager_hut", size=7, world="outpost")
R = d.random
TOP = 9                                                          # The floor of the head


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what carries it: heavy, because it is tall

for x in (1, 5):
    d.box(x, -5, 6, x, -1, 6, log("wood_log"))
    d.box(x, -1, 0, x, -1, 5, log("wood_beam", "z"))
    for i in range(4):
        d.set(x, i - 5, 5 - i, stairs("wood", "north")), d.set(x, i - 4, 5 - i, stairs("wood", "south", top=True))
        d.set(x, i - 5, 4 - i, stairs("wood", "south", top=True))
for z in (1, 4):
    d.box(0, -1, z, 6, -1, z, log("wood_log", "x"))
d.box(1, -4, 6, 5, -4, 6, log("wood_beam", "x"))
d.box(3, -3, 2, 3, -1, 2, "iron_chain[axis=y]"), d.set(3, -4, 2, "iron_bars")

# ---------------------------------------------------------------- the shaft, x 1-5, z 1-5

d.box(1, 0, 1, 5, 0, 5, "floor")
d.box(0, 0, 6, 6, 0, 6, "wood")
d.walls(1, 1, 1, 5, 3, 5, "wall")
d.walls(1, 4, 1, 5, 6, 5, lambda x, y, z: "accent" if (x + 2 * y + z) % 5 == 0 else "wood")
d.walls(1, 7, 1, 5, 8, 5, "wood")
d.box(5, 4, 2, 5, 6, 3, "wall")                                  # Patches
d.box(2, 4, 5, 3, 5, 5, "green_terracotta"), d.set(2, 6, 1, "gray_wool")
for x in (1, 5):
    for z in (1, 5):
        d.box(x, 0, z, x, 8, z, log("dark_oak_log"))
d.clear(3, 1, 5, 3, 2, 5)
d.set(3, 3, 5, log("dark_oak_log", "x"))
d.box(1, 7, 2, 1, 7, 4, log("dark_oak_log", "z")), d.box(5, 7, 2, 5, 7, 4, log("dark_oak_log", "z"))
d.box(2, 7, 1, 4, 7, 1, log("dark_oak_log", "x")), d.box(2, 7, 5, 4, 7, 5, log("dark_oak_log", "x"))

# The winding stair: a block up at every step, once round and one more
RING = [(2, 4, "west"), (2, 3, "north"), (2, 2, "north"), (3, 2, "east"), (4, 2, "east"), (4, 3, "south"), (4, 4, "south"), (3, 4, "west"), (2, 4, "west")]
d.box(3, 1, 3, 3, 9, 3, log("dark_oak_log"))
for i, (x, z, side) in enumerate(RING):
    d.set(x, i + 1, z, stairs("wood", side))
    if i:
        d.set(x, i, z, stairs("wood", {"west": "east", "north": "south", "east": "west", "south": "north"}[side], top=True))
for x, y, z in ((1, 4, 3), (3, 6, 1), (5, 8, 3), (3, 5, 5)):      # Slits at the height of whoever stands on the stair
    d.clear(x, y, z, x, y, z)
d.clear(5, 8, 3, 5, 8, 3), d.set(5, 6, 3, "wood")
for x, y, z, side in ((0, 4, 3, "west"), (3, 6, 0, "north")):     # Their shutters
    d.set(x, y + 1, z, trap("dark_oak", side, "bottom"))
d.box(4, 1, 2, 4, 2, 2, "barrel[facing=south]"), d.set(4, 1, 3, "decorated_pot")

# ---------------------------------------------------------------- the head, hanging over on all sides

d.box(0, TOP, 0, 6, TOP, 6, "wood")
for a in range(0, 7):
    d.set(a, TOP, 0, log("wood_beam", "x")), d.set(a, TOP, 6, log("wood_beam", "x"))
    d.set(0, TOP, a, log("wood_beam", "z")), d.set(6, TOP, a, log("wood_beam", "z"))
for a in (1, 3, 5):                                              # Knees
    d.set(a, 8, 0, stairs("wood", "south", top=True)), d.set(a, 8, 6, stairs("wood", "north", top=True))
    d.set(0, 8, a, stairs("wood", "east", top=True)), d.set(6, 8, a, stairs("wood", "west", top=True))
for x, z, side in ((3, 6, "north"), (6, 3, "west"), (0, 3, "east")):   # Trapdoors to shoot straight down
    d.set(x, TOP, z, trap("dark_oak", side, "top"))
    d.clear(x, 8, z, x, 8, z)
d.clear(3, TOP, 4, 4, TOP, 4), d.clear(4, TOP, 3, 4, TOP, 3)
d.set(2, TOP, 4, stairs("wood", "west"))
for a in range(0, 7):                                            # The breastwork: a different sheet on each side
    d.set(a, 10, 6, "wood" if a not in (4, 5) else "green_terracotta"), d.set(a, 10, 0, "wall")
    d.set(0, 10, a, "accent" if a > 2 else "wood"), d.set(6, 10, a, "wood" if a != 2 else "accent")
    for x, z in ((a, 0), (0, a), (6, a)):
        d.set(x, 12, z, "wood")
    d.set(a, 12, 6, log("wood_beam", "x"))
for x, z in ((0, 0), (6, 0), (0, 6), (6, 6)):
    d.box(x, 10, z, x, 12, z, log("dark_oak_log"))
for x, z in ((3, 0), (0, 2), (6, 4), (1, 0), (0, 4), (6, 1)):     # Between them one long slit
    d.set(x, 11, z, "wood")
d.set(5, 11, 0, trap("dark_oak", "north", open=True)), d.set(6, 11, 5, trap("dark_oak", "east", open=True))
d.set(2, 11, 6, "dark_oak_fence")
d.hip_roof(0, 0, 6, 6, 13, height=3)
d.set(3, 15, 3, "roof"), d.set(3, 16, 3, "black_banner[rotation=2]")
for x, y, z in ((1, 14, 4), (4, 13, 6)):                          # Holes in the roof, and what was put over them
    d.set(x, y, z, stairs("gray_wool", "east" if x == 1 else "north"))
for x, z in ((0, 0), (6, 6), (0, 6), (6, 0)):
    d.set(x, 14, z, "dark_oak_fence")
d.set(3, 10, 3, "lantern")
d.loot(1, 10, 1, "armory", "south")
d.set(2, 10, 1, "barrel[facing=up]")
d.set(5, 10, 1, "fletching_table"), d.set(5, 10, 2, "hay_block[axis=x]")
d.set(1, 10, 5, stairs("dark_oak", "west")), d.set(1, 10, 3, "gray_carpet"), d.set(1, 10, 2, "gray_carpet")
d.set(5, 10, 5, "barrel[facing=up]"), d.set(5, 11, 5, "candle[candles=2,lit=true]")
d.life(3, 10, 2, "pillager")

d.set(6, 7, 5, "lantern[hanging=true]"), d.set(0, 7, 1, "lantern[hanging=true]")
d.box(0, 6, 5, 0, 7, 5, "iron_chain[axis=y]"), d.set(0, 5, 5, "copper_grate")    # Somebody's birdcage, much too high

# ---------------------------------------------------------------- the foot

for x, h in ((0, 2), (1, 1), (5, 1), (6, 2)):
    d.box(x, 1, 6, x, h, 6, "wood_fence")
for x, y, colour in ((2, 7, "gray"), (4, 7, "black")):
    d.set(x, y, 6, f"{colour}_wall_banner[facing=south]")
d.set(1, 2, 6, "lantern")
d.set(4, 2, 5, "target"), d.set(4, 2, 6, "tripwire_hook[facing=south]")
for x, y in ((2, 3), (4, 4)):
    d.set(x, y, 6, "tripwire_hook[facing=south]")                # Bolts that missed the door
for y, x, z, side in ((3, 0, 2, "west"), (3, 6, 4, "east"), (5, 6, 2, "east"), (2, 6, 2, "east")):
    d.set(x, y, z, trap("dark_oak", side, open=True))
d.save()
