"""The stores: everything two cities and four villages will no longer miss, in boxes stacked as badly as their contents. Below a shed with one narrow
way round, on top of it, crosswise, a cargo box, and on that whatever did not fit. Somebody skims off the best: behind the back wall of the shed
there is a cell one block wide, neat and lit, which shows only through a grating. The way in leads over the beam ends on the west side and round
the back, under a cloth.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_stores", "Stores", type="pillager_hut", size=11, world="outpost")
R = d.random


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what carries it

for x in (1, 5, 9):
    d.box(x, -5, 10, x, -1, 10, log("wood_log"))
    d.box(x, -1, 0, x, -1, 9, log("wood_beam", "z"))
    for i in range(4):
        d.set(x, i - 5, 9 - i, stairs("wood", "north")), d.set(x, i - 5, 8 - i, stairs("wood", "south", top=True))
for z in (1, 5, 9):                                              # Cross beams, whose ends stick out to the west
    d.box(0, -1, z, 10, -1, z, log("wood_log", "x"))
d.box(3, -3, 3, 3, -1, 3, "iron_chain[axis=y]"), d.set(3, -4, 3, "barrel[facing=up]")
d.box(7, -2, 2, 7, -2, 2, "iron_chain[axis=y]"), d.set(7, -3, 2, "hay_block[axis=z]")

# ---------------------------------------------------------------- the shed, x 1-8, z 1-9

d.box(1, 0, 1, 8, 0, 9, "floor")
d.box(0, 0, 10, 10, 0, 10, "wood"), d.box(9, 0, 5, 10, 0, 9, "wood")
d.walls(1, 1, 1, 8, 4, 9, "wood")
d.box(1, 1, 5, 1, 3, 9, "wall"), d.box(1, 1, 9, 3, 2, 9, "accent"), d.box(6, 1, 9, 8, 4, 9, "wall")
d.box(5, 1, 1, 8, 4, 1, "wall"), d.box(8, 1, 1, 8, 4, 4, "accent")
for x, z in ((1, 1), (8, 1), (1, 9), (8, 9), (1, 5)):
    d.box(x, 0, z, x, 4, z, log("dark_oak_log"))
d.clear(4, 1, 9, 5, 3, 9)
d.box(3, 4, 9, 6, 4, 9, log("dark_oak_log", "x")), d.box(3, 1, 9, 3, 3, 9, log("dark_oak_log"))
d.box(1, 5, 1, 1, 5, 9, stairs("roof", "east"))
d.box(2, 5, 8, 8, 5, 9, "roof"), d.box(1, 5, 9, 8, 5, 9, stairs("roof", "north")), d.box(2, 5, 8, 8, 5, 8, "roof")
d.set(7, 2, 9, "iron_bars"), d.set(1, 2, 7, "iron_bars"), d.set(2, 3, 9, "iron_bars")

# ---------------------------------------------------------------- the cargo box, x 2-10, z 1-7


def rib(x, y, z):
    """Corrugated sheet, in the colours of a shipping line that nobody remembers."""
    return "cyan_concrete" if (x + z) % 2 or y in (5, 9) else "cyan_terracotta"


d.box(2, 5, 1, 10, 5, 7, "wood")
d.walls(2, 5, 1, 10, 8, 7, rib)
d.box(2, 9, 1, 10, 9, 7, rib), d.box(3, 9, 2, 9, 9, 6, "roof")
for x, z in ((2, 1), (10, 1), (2, 7), (10, 7)):
    d.box(x, 5, z, x, 9, z, "light_gray_concrete")
for a in (3, 7):                                                 # Mended with whatever was there
    d.box(a, 6, 1, a + 1, 7, 1, "wood")
d.box(4, 6, 7, 5, 7, 7, "accent")
d.box(2, 6, 3, 2, 7, 4, "wood")
for x, y, z in ((7, 7, 7), (3, 7, 7), (5, 7, 1), (2, 7, 5)):
    d.clear(x, y, z, x, y, z)
d.set(5, 7, 1, "iron_bars"), d.set(3, 7, 7, "iron_bars")
d.clear(10, 6, 3, 10, 7, 5), d.box(10, 6, 3, 10, 6, 5, "wood_fence")          # The end stands open, for the hoist
d.box(10, 8, 3, 10, 8, 5, log("dark_oak_log", "z"))
d.box(10, 0, 7, 10, 4, 7, log("wood_log")), d.set(10, 4, 6, stairs("wood", "south", top=True)), d.set(9, 4, 7, stairs("wood", "east", top=True))
d.box(9, 4, 2, 9, 4, 3, stairs("wood", "west", top=True)), d.set(9, 3, 2, "wood"), d.set(9, 2, 2, stairs("wood", "west", top=True))

d.flight(7, 1, 8, "north", 5)

# ---------------------------------------------------------------- the cell behind the wall, and the way there

d.box(2, 1, 3, 7, 4, 3, "wood")
for i, z in enumerate(range(9, -1, -1)):
    d.set(0, 0, z, [trap("wood", "east", "top"), log("wood_log", "x"), trap("dark_oak", "east", "top"), slab("wood", top=True)][i % 4])
d.set(0, 0, 9, log("wood_log", "x")), d.set(0, 0, 5, log("wood_log", "x")), d.set(0, 0, 1, log("wood_log", "x"))
for x in (1, 2, 3, 4):
    d.set(x, 0, 0, log("wood_beam", "z") if x == 1 else trap("wood", "south", "top") if x % 2 else slab("dark_oak", top=True))
d.set(0, 1, 9, "wood_fence_gate[facing=south,open=false]")
d.clear(3, 1, 1, 3, 2, 1), d.set(3, 3, 0, "gray_wall_banner[facing=north]")
d.set(5, 3, 0, "black_wall_banner[facing=north]"), d.set(7, 4, 0, "gray_wall_banner[facing=north]")
d.loot(7, 1, 2, "treasure", "west")
d.set(6, 1, 2, "red_carpet"), d.set(5, 1, 2, "red_carpet"), d.set(4, 1, 2, "red_carpet")
d.set(2, 1, 2, "gold_block"), d.set(2, 2, 2, "lantern")
for x in (4, 5, 6):                                              # A shelf with the pretty things, dusted
    d.set(x, 4, 2, "wood_shelf[facing=south]")
d.set(5, 2, 3, "iron_bars")
d.set(7, 3, 2, "wood_shelf[facing=west]")

# ---------------------------------------------------------------- the stock, below

STACKS = {(2, 4): ["barrel[facing=up]", "barrel[facing=east]", "red_wool"], (3, 4): ["bookshelf", "bookshelf", slab("wood")],
          (4, 4): ["white_concrete", "white_concrete", trap("iron", "north")], (5, 4): ["chiseled_bookshelf[facing=south]"],
          (6, 4): ["black_concrete", "black_stained_glass", "decorated_pot"],
          (2, 5): ["yellow_wool", "light_blue_wool"], (2, 7): ["hay_block", "melon", "decorated_pot"], (2, 8): ["barrel[facing=east]", "waxed_copper_block", "potted_cactus"],
          (4, 6): ["jukebox", "bell[attachment=floor,facing=south]"], (3, 8): ["dark_oak_log[axis=x]"]}
for (x, z), pile in STACKS.items():
    for y, block in enumerate(pile):
        d.set(x, y + 1, z, block)
d.loot(2, 1, 6, "shop", "east")
d.set(6, 1, 7, "green_concrete"), d.set(6, 1, 6, "green_concrete"), d.set(6, 2, 7, trap("iron", "north"))    # Half a car
d.set(6, 1, 5, "gray_stained_glass")
d.set(5, 4, 6, "lantern[hanging=true]")
d.life(4, 1, 7, "vindicator")

# ---------------------------------------------------------------- the stock, above

for (x, z), pile in {(3, 6): ["orange_wool", "orange_wool"], (4, 6): ["barrel[facing=up]", "glass"], (5, 6): ["white_wool_slab[type=bottom]"], (6, 6): [],
                     (9, 6): ["iron_block", "barrel[facing=west]"], (9, 2): ["barrel[facing=up]", "barrel[facing=south]", "decorated_pot"], (8, 2): ["loom[facing=south]"],
                     (6, 2): ["white_concrete", "white_concrete"], (5, 2): ["cauldron"], (3, 4): ["pink_wool"], (3, 5): ["purple_wool", "white_wool"]}.items():
    for y, block in enumerate(pile):
        d.set(x, y + 6, z, block)
d.box(6, 6, 5, 6, 6, 6, "wood_fence"), d.box(8, 6, 5, 8, 6, 6, "wood_fence")
d.loot(4, 6, 2, "warehouse", "south")
d.box(3, 6, 2, 3, 8, 2, "ladder[facing=east]"), d.set(3, 9, 2, trap("wood", "east", open=True))
d.set(6, 8, 4, "lantern[hanging=true]")

# ---------------------------------------------------------------- on the roof: what did not fit

# Somebody's statue, off its pedestal and lashed down with chains
d.set(9, 10, 3, "trim"), d.set(9, 10, 2, stairs("trim", "south")), d.set(9, 11, 3, "trim_wall")
d.set(9, 12, 3, "trim"), d.set(9, 12, 2, stairs("trim", "south", top=True)), d.set(9, 12, 4, stairs("trim", "north"))
d.set(9, 13, 4, "trim_wall"), d.set(9, 13, 3, "trim"), d.set(9, 14, 3, slab("trim"))
d.set(9, 11, 4, "iron_chain[axis=y]"), d.set(9, 10, 4, "iron_chain[axis=y]"), d.set(9, 11, 2, "iron_chain[axis=y]")
# Furniture, up to where it began to sway
d.box(4, 10, 5, 5, 12, 5, "spruce_planks"), d.box(4, 10, 6, 5, 12, 6, trap("spruce", "south", open=True))    # A wardrobe
d.set(4, 13, 5, stairs("red_wool", "west")), d.set(5, 13, 5, "potted_fern")
d.box(6, 10, 5, 7, 10, 5, "barrel[facing=up]"), d.set(6, 11, 5, "barrel[facing=south]"), d.set(7, 11, 5, "copper_grate")
d.set(6, 12, 5, stairs("dark_oak", "south", top=True))
d.set(6, 10, 6, "yellow_wool"), d.set(7, 10, 6, stairs("quartz", "west", top=True)), d.set(8, 10, 6, stairs("quartz", "east", top=True))
d.set(5, 10, 4, "orange_wool"), d.set(4, 10, 4, "white_wool"), d.set(4, 11, 4, "light_blue_wool"), d.set(6, 10, 4, "bookshelf")
d.set(6, 11, 4, slab("gray_wool")), d.set(3, 10, 5, stairs("gray_wool", "east")), d.set(3, 10, 4, stairs("gray_wool", "east"))
d.set(3, 10, 6, stairs("black_wool", "east"))
# A street lamp, burning here instead of there
d.box(2, 10, 7, 2, 13, 7, "trim_wall"), d.set(2, 14, 7, slab("trim")), d.set(3, 14, 7, slab("trim")), d.set(3, 13, 7, "lantern[hanging=true]")
for x, z in ((2, 1), (4, 1), (6, 1), (8, 1), (10, 1), (10, 5), (10, 7), (2, 3)):
    d.set(x, 10, z, "wood_fence")

# ---------------------------------------------------------------- the hoist, with the day's takings

d.box(8, 9, 8, 8, 9, 10, log("dark_oak_log", "z")), d.set(8, 8, 8, stairs("dark_oak", "north", top=True))
d.box(8, 6, 10, 8, 8, 10, "iron_chain[axis=y]"), d.set(8, 5, 10, "barrel[facing=up]")

# ---------------------------------------------------------------- the front, and the heap that is still to be sorted

d.box(10, 1, 9, 10, 2, 9, "barrel[facing=up]"), d.set(10, 1, 8, "white_concrete"), d.set(10, 2, 8, trap("iron", "north"))
d.set(9, 1, 9, "magenta_wool"), d.set(9, 1, 8, "hay_block"), d.set(9, 2, 9, "decorated_pot"), d.set(9, 2, 8, "lime_wool"), d.set(10, 3, 9, "potted_poppy")
d.set(9, 1, 10, "black_concrete"), d.set(9, 2, 10, "lime_stained_glass"), d.set(9, 3, 10, "yellow_stained_glass"), d.set(9, 4, 10, "red_stained_glass"), d.set(9, 5, 10, slab("black_concrete"))   # A traffic light
d.box(10, 1, 5, 10, 1, 6, "wood_fence"), d.box(9, 1, 5, 9, 1, 5, "wood_fence")
d.set(10, 1, 10, "wood_fence")
for x, h in ((0, 2), (1, 1), (2, 1), (7, 1)):
    d.box(x, 1, 10, x, h, 10, "wood_fence")
d.set(6, 3, 10, "lantern[hanging=true]"), d.set(6, 4, 10, stairs("dark_oak", "north", top=True))
d.set(3, 3, 10, "gray_wall_banner[facing=south]")
d.save()
