"""The cage: a crane made of road sign posts holds it out over the water, under a cloth, with something heavy inside that breathes. The guard sits with
his back to it. The doors open by hand, for whoever has the nerve; along the jib lies what the guard keeps from the others.

The sides are closed iron bars, so nobody can shoot in or out until the doors stand open.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_cage", "Cage over the water", type="pillager_hut", size=9, world="outpost", entrance=5)
R = d.random


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- the deck, x 0-8, z 5-8, on its brackets

for x in (0, 3, 8):
    d.box(x, -5, 8, x, -1, 8, log("wood_log"))
    d.box(x, -1, 5, x, -1, 7, log("wood_beam", "z"))
    for i in range(3):
        d.set(x, i - 4, 7 - i, stairs("wood", "north")), d.set(x, i - 5, 7 - i, stairs("wood", "south", top=True))
d.box(0, -1, 5, 8, -1, 5, log("wood_log", "x"))
d.box(0, 0, 5, 8, 0, 8, lambda x, y, z: "wood" if (x * 3 + z) % 5 else "floor")
d.set(7, 0, 5, trap("dark_oak", "north", "top"))

# ---------------------------------------------------------------- the cage: inside x 4-5, z 1-2, y 1-3

d.box(3, 0, 0, 6, 0, 3, "wood")
d.box(3, -1, 0, 6, -1, 3, None)
for x, z in ((3, 0), (6, 0), (3, 3), (6, 3)):
    d.box(x, -1, z, x, 4, z, log("dark_oak_log"))
    d.set(x, -2, z, "wood_fence"), d.set(x, 5, z, "wood_fence")
d.box(4, 1, 0, 5, 3, 0, "iron_bars"), d.box(3, 1, 1, 3, 3, 2, "iron_bars"), d.box(6, 1, 1, 6, 3, 2, "iron_bars")
d.box(4, 4, 0, 5, 4, 3, "wood"), d.box(3, 4, 1, 6, 4, 2, "wood")
d.door(4, 1, 3, "north", hinge="left"), d.door(5, 1, 3, "north", hinge="right")
d.set(4, 3, 3, trap("wood", "north", "top", open=True)), d.set(5, 3, 3, trap("wood", "north", "top", open=True))
d.box(4, 0, 4, 5, 0, 4, slab("wood", top=True))                  # Two loose planks lead over
d.set(3, 3, 1, "gray_wool"), d.set(3, 3, 2, "gray_wool"), d.set(3, 2, 2, "gray_wool")    # The cloth, torn on the east side
d.set(6, 3, 2, "gray_wool"), d.set(4, 3, 0, "gray_wool")
d.box(3, 5, 1, 6, 5, 2, "gray_carpet")
for x in (4, 5):
    d.set(x, 5, 0, "dark_oak_fence"), d.set(x, 5, 3, "dark_oak_fence")
d.life(4, 1, 2, "iron_golem")

# ---------------------------------------------------------------- the crane

for x in (2, 7):                                                 # Two legs, leaning together
    d.box(x, 1, 6, x, 6, 6, log("wood_log"))
    d.set(x, 7, 6, stairs("wood", "east" if x == 2 else "west")), d.set(x, 1, 5, stairs("wood", "south"))
for x in (3, 6):
    d.set(x, 6, 6, stairs("wood", "west" if x == 3 else "east", top=True)) if x == 6 else d.box(x, 1, 6, x, 6, 6, log("wood_log"))
    d.set(x, 7, 6, log("wood_beam", "x"))
    d.box(x, 8, 6, x, 9, 6, log("wood_log"))
d.box(3, 10, 6, 6, 10, 6, log("wood_beam", "x"))
d.box(4, 7, 6, 5, 7, 6, log("wood_beam", "x"))
for z in range(0, 9):                                            # The jib, two beams wide, a little higher at the far end
    y = 11 if z > 3 else 12
    for x in (4, 5):
        d.set(x, y, z, log("wood_beam", "z") if x == 4 or z % 3 else slab("wood", top=True))
d.box(4, 11, 3, 5, 11, 3, stairs("wood", "north", top=True))
for x, z in ((3, 0), (6, 0), (3, 3), (6, 3)):
    d.set(x, 12, z, "wood"), d.box(x, 6, z, x, 11, z, "iron_chain[axis=y]")

d.box(3, 1, 7, 3, 10, 7, "ladder[facing=south]")
# The lights that make it look inviting
d.set(4, 10, 7, "lantern[hanging=true]"), d.set(5, 10, 8, "lantern[hanging=true]"), d.set(4, 11, 0, "lantern[hanging=true]")
d.set(4, 12, 8, "wood_fence"), d.set(5, 12, 8, "wood_fence")
for z in (0, 1):                                                 # The nest at the tip
    d.set(3, 12, z, "wood"), d.set(6, 12, z, "wood")
    d.set(3, 13, z, "wood_fence"), d.set(6, 13, z, "wood_fence")
d.set(5, 13, 0, "wood_fence"), d.set(6, 14, 0, "wood_fence")
d.set(6, 15, 0, "black_banner[rotation=6]")
d.loot(4, 13, 0, "treasure", "south")

# ---------------------------------------------------------------- the winch: the drum is a gatepost, the wheel came off a cart

d.set(6, 1, 7, "wood_fence"), d.set(8, 1, 7, "wood_fence")
d.set(7, 2, 7, "polished_basalt[axis=x]"), d.set(6, 2, 7, "polished_basalt[axis=x]"), d.set(8, 2, 7, log("dark_oak_log", "x"))
d.box(6, 3, 7, 6, 10, 7, "iron_chain[axis=y]"), d.set(6, 11, 7, log("dark_oak_log", "z"))
d.set(8, 3, 7, trap("dark_oak", "west", open=True)), d.set(8, 2, 6, trap("dark_oak", "west", open=True)), d.set(8, 2, 8, trap("dark_oak", "west", open=True))

# ---------------------------------------------------------------- the guard's corner

d.box(0, 1, 5, 0, 3, 7, lambda x, y, z: "wall" if y < 3 or z == 5 else "wood")
d.box(1, 1, 5, 2, 3, 5, lambda x, y, z: "accent" if x == 1 else "wood")
d.box(0, 1, 8, 0, 3, 8, log("dark_oak_log"))
d.clear(0, 2, 6, 0, 2, 6)
for x in range(0, 3):
    for z in range(5, 9):
        if (x, z) == (2, 6):
            continue
        d.set(x, 4, z, stairs("gray_wool" if z in (6, 7) else "roof", "east") if x == 0 else "gray_wool" if z in (6, 7) else "roof")
d.box(1, 1, 8, 2, 1, 8, "wood_fence"), d.set(2, 2, 8, "wood_fence"), d.set(2, 3, 8, "wood_fence")
d.set(1, 1, 7, stairs("dark_oak", "north"))                      # The stool
d.set(1, 1, 6, "barrel[facing=up]"), d.set(1, 2, 6, "candle[candles=2,lit=true]")
d.set(1, 3, 6, "tripwire_hook[facing=south]")
d.life(2, 1, 7, "pillager")

# ---------------------------------------------------------------- the edges

d.set(3, 1, 5, "wood_fence"), d.box(8, 1, 5, 8, 2, 5, "wood_fence"), d.set(8, 1, 6, "wood_fence")
d.set(8, 1, 8, "wood_fence"), d.set(7, 1, 8, "wood_fence")
d.set(6, 1, 5, "barrel[facing=up]"), d.set(6, 2, 5, "potted_poppy")   # Somebody is kind to it
d.save()
